// The rules for how power moves. This is the only place they live.
//
// Nothing here knows about Unreal, so tests/power_grid_test.cpp can check it in a second
// without the engine. Everything on the street is a "part", and each part is fed by one other
// part, back to the substation:
//
//   substation -> switch -> main line -> fuse -> side line -> transformer -> house
//
// Think of a part as a piece of wire with a far end. Power reaches the far end when the part
// it is fed by has power and nothing in this part is open or broken.
#pragma once

#include <vector>

namespace PowerGrid
{
	constexpr int Substation = -1; // "Fed by" value for anything connected straight to the substation.

	enum class EKind { Switch, Fuse, Line, Transformer, Load }; // A load is anything that lights up.

	enum class EFault
	{
		None,
		Broken, // A gap. Everything below it is dark, and nothing trips.
		Shorted // Something is touching the line. The nearest closed fuse or switch above it opens.
	};

	enum class ERepair { Fixed, NothingWrong, Shocked };

	struct FPart
	{
		EKind Kind = EKind::Line;
		int FedBy = Substation;
		EFault Fault = EFault::None;
		bool bClosed = true;     // Switches and fuses only. A blown fuse is an open one.
		bool bGenerator = false; // A home generator is running and wired into this house.
		bool bGrounded = false;  // The crew's grounds are clamped to the far end, tying it to the earth.
	};

	// What happened after a change, so the game can show it.
	struct FReport
	{
		struct FOpened { int Device; int Cause; }; // Cause is the part that was shorted or grounded.
		std::vector<FOpened> Opened;
		std::vector<int> Flashed;          // Loads that had power for a moment, then lost it.
		std::vector<int> RuinedGenerators; // Still running when the real power came back.
		std::vector<int> StalledGenerators; // Tried to run on a grounded line.
	};

	class FRules
	{
	public:
		// Add a part after the part that feeds it. Returns its number.
		int Add(EKind Kind, int FedBy)
		{
			FPart Part;
			Part.Kind = Kind;
			Part.FedBy = FedBy;
			Parts.push_back(Part);
			return static_cast<int>(Parts.size()) - 1;
		}

		FPart& operator[](int Part) { return Parts[Part]; }
		const FPart& operator[](int Part) const { return Parts[Part]; }
		int Num() const { return static_cast<int>(Parts.size()); }

		// Does power from the substation reach the far end of this part?
		bool HasPower(int Part) const
		{
			for (int P = Part; P != Substation; P = Parts[P].FedBy)
			{
				if (!Conducts(P)) return false;
			}
			return true;
		}

		bool IsLit(int Part) const { return HasPower(Part) || Parts[Part].bGenerator; }

		// Would touching this part hurt you? Both ends count: an open fuse can be dead on top
		// and live underneath, which is what a generator does.
		bool IsLive(int Part) const
		{
			const int Above = Parts[Part].FedBy;
			return Above == Substation || HasPower(Above) || HasPower(Part) || IsBackfed(Above) || IsBackfed(Part);
		}

		// Is a generator pushing power into the far end of this part?
		bool IsBackfed(int Part) const
		{
			if (Part == Substation) return false;
			for (int G = 0; G < Num(); ++G)
			{
				if (Parts[G].bGenerator && Connected(G, Part)) return true;
			}
			return false;
		}

		FReport SetSwitch(int Part, bool bClosed)
		{
			Parts[Part].bClosed = bClosed;
			return Settle();
		}

		// Fix a fault or replace a blown fuse. A live part shocks you and stays broken.
		ERepair Repair(int Part)
		{
			FPart& P = Parts[Part];
			const bool bBlown = P.Kind == EKind::Fuse && !P.bClosed;
			if (P.Fault == EFault::None && !bBlown) return ERepair::NothingWrong;
			if (IsLive(Part)) return ERepair::Shocked;
			P.Fault = EFault::None;
			P.bClosed = true;
			return ERepair::Fixed;
		}

		// Clamp the line to the earth. Any power that reaches it then has somewhere to go that is
		// not you: a generator stalls, and the fuse or switch above it opens. That is also what
		// happens to the whole street if you forget to take them off. Returns false, and does
		// nothing, if the line is live.
		bool Ground(int Part)
		{
			if (IsLive(Part)) return false;
			Parts[Part].bGrounded = true;
			return true;
		}

		void Unground(int Part) { Parts[Part].bGrounded = false; }

		FReport SetGenerator(int Part, bool bRunning)
		{
			Parts[Part].bGenerator = bRunning;
			return Settle();
		}

	private:
		std::vector<FPart> Parts;

		bool Conducts(int Part) const { return Parts[Part].bClosed && Parts[Part].Fault != EFault::Broken; }

		// Is there an unbroken path between the far ends of two parts?
		bool Connected(int A, int B) const
		{
			// Walk both up to the part they share. Every part stepped through must conduct.
			while (A != B)
			{
				int& Deeper = Depth(A) >= Depth(B) ? A : B;
				if (Deeper == Substation || !Conducts(Deeper)) return false;
				Deeper = Parts[Deeper].FedBy;
			}
			return A != Substation; // Two streets joined only at the substation do not feed each other.
		}

		int Depth(int Part) const
		{
			int D = 0;
			for (; Part != Substation; Part = Parts[Part].FedBy) ++D;
			return D;
		}

		bool TouchesGround(int Part) const
		{
			for (int P = 0; P < Num(); ++P)
			{
				if (Parts[P].bGrounded && Connected(P, Part)) return true;
			}
			return false;
		}

		// Let shorts and grounds open whatever protects them until the grid is quiet.
		FReport Settle()
		{
			FReport Report;
			std::vector<bool> bHadPower(Parts.size());
			for (int P = 0; P < Num(); ++P) bHadPower[P] = HasPower(P);

			for (int P = 0; P < Num(); ++P)
			{
				if (!Parts[P].bGenerator || !TouchesGround(P)) continue;
				Parts[P].bGenerator = false;
				Report.StalledGenerators.push_back(P);
			}
			for (int P = 0; P < Num(); ++P)
			{
				// Checked nearest the substation first, because parts are added after what feeds them.
				if ((Parts[P].Fault != EFault::Shorted && !Parts[P].bGrounded) || !HasPower(P)) continue;
				const int Device = ProtectedBy(P);
				if (Device == Substation) continue;
				Parts[Device].bClosed = false;
				Report.Opened.push_back({Device, P});
			}
			for (int P = 0; P < Num(); ++P)
			{
				if (Parts[P].bGenerator && HasPower(P))
				{
					Parts[P].bGenerator = false;
					Report.RuinedGenerators.push_back(P);
				}
				if (Parts[P].Kind == EKind::Load && bHadPower[P] && !HasPower(P)) Report.Flashed.push_back(P);
			}
			return Report;
		}

		// The nearest fuse or switch above a part. Grounds under a fuse are below that fuse.
		int ProtectedBy(int Part) const
		{
			int P = Parts[Part].bGrounded ? Part : Parts[Part].FedBy;
			while (P != Substation && Parts[P].Kind != EKind::Fuse && Parts[P].Kind != EKind::Switch) P = Parts[P].FedBy;
			return P;
		}
	};
}
