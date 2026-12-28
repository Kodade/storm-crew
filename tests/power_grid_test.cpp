// Checks the power rules without Unreal. Run by scripts/accept.sh.
#include "../Source/StormCrew/PowerGridRules.h"

#include <cstdio>

using namespace PowerGrid;

static int Failures = 0;
#define CHECK(Condition) \
	do { if (!(Condition)) { std::printf("FAIL %s:%d  %s\n", __func__, __LINE__, #Condition); ++Failures; } } while (0)

// The same shape as the first street.
struct FStreet
{
	FRules G;
	int Switch, FuseA, TransformerA, House1, Wire2, House2;
	int MainLine, FuseB, TransformerB, House4, House5;
	int SideFuse, SideLine, TransformerC, House6, TransformerD, House8;

	FStreet()
	{
		Switch = G.Add(EKind::Switch, Substation);
		G[Switch].bClosed = false;
		FuseA = G.Add(EKind::Fuse, Switch);
		TransformerA = G.Add(EKind::Transformer, FuseA);
		House1 = G.Add(EKind::Load, TransformerA);
		Wire2 = G.Add(EKind::Line, TransformerA);
		House2 = G.Add(EKind::Load, Wire2);
		MainLine = G.Add(EKind::Line, Switch);
		FuseB = G.Add(EKind::Fuse, MainLine);
		TransformerB = G.Add(EKind::Transformer, FuseB);
		House4 = G.Add(EKind::Load, TransformerB);
		House5 = G.Add(EKind::Load, TransformerB);
		SideFuse = G.Add(EKind::Fuse, MainLine);
		SideLine = G.Add(EKind::Line, SideFuse);
		TransformerC = G.Add(EKind::Transformer, SideLine);
		House6 = G.Add(EKind::Load, TransformerC);
		TransformerD = G.Add(EKind::Transformer, SideLine);
		House8 = G.Add(EKind::Load, TransformerD);
	}

	int LitHouses() const
	{
		int N = 0;
		for (int P = 0; P < G.Num(); ++P) N += G[P].Kind == EKind::Load && G.IsLit(P);
		return N;
	}
};

static void HealthyStreetFollowsTheSwitch()
{
	FStreet S;
	CHECK(S.LitHouses() == 0);
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(S.LitHouses() == 6);
	CHECK(R.Opened.empty() && R.Flashed.empty());
	S.G.SetSwitch(S.Switch, false);
	CHECK(S.LitHouses() == 0);
}

static void BrokenWireDarkensOnlyWhatIsBelowIt()
{
	FStreet S;
	S.G[S.Wire2].Fault = EFault::Broken;
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(S.G[S.Switch].bClosed);
	CHECK(R.Opened.empty());
	CHECK(!S.G.IsLit(S.House2));
	CHECK(S.LitHouses() == 5);
}

static void ShortOnTheMainLineTripsTheSwitch()
{
	FStreet S;
	S.G[S.MainLine].Fault = EFault::Shorted;
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G[S.Switch].bClosed);
	CHECK(S.LitHouses() == 0);
	CHECK(R.Opened.size() == 1 && R.Opened[0].Device == S.Switch && R.Opened[0].Cause == S.MainLine);
	CHECK(R.Flashed.size() == 6);
}

static void ShortOnTheSideLineBlowsItsFuseAndSavesTheRest()
{
	FStreet S;
	S.G[S.SideLine].Fault = EFault::Shorted;
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(S.G[S.Switch].bClosed);
	CHECK(!S.G[S.SideFuse].bClosed);
	CHECK(S.LitHouses() == 4);
	CHECK(R.Opened.size() == 1 && R.Opened[0].Device == S.SideFuse && R.Opened[0].Cause == S.SideLine);
	CHECK(R.Flashed.size() == 2);
}

static void BadTransformerBlowsItsOwnFuse()
{
	FStreet S;
	S.G[S.TransformerB].Fault = EFault::Shorted;
	S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G[S.FuseB].bClosed);
	CHECK(S.G[S.Switch].bClosed);
	CHECK(S.LitHouses() == 4);
}

static void BlownFuseDarkensOnlyWhatIsBelowIt()
{
	FStreet S;
	S.G[S.FuseB].bClosed = false;
	S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G.IsLit(S.House4) && !S.G.IsLit(S.House5));
	CHECK(S.LitHouses() == 4);
	S.G.SetSwitch(S.Switch, false);
	CHECK(S.G.Repair(S.FuseB) == ERepair::Fixed);
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.LitHouses() == 6);
}

static void TwoShortsTakeTwoTrips()
{
	FStreet S;
	S.G[S.MainLine].Fault = EFault::Shorted;
	S.G[S.SideLine].Fault = EFault::Shorted;
	S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G[S.Switch].bClosed);
	CHECK(S.G[S.SideFuse].bClosed); // The switch went first, so the side line never got the chance.
	CHECK(S.G.Repair(S.MainLine) == ERepair::Fixed);
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.G[S.Switch].bClosed);
	CHECK(!S.G[S.SideFuse].bClosed);
}

static void NewFuseBeforeClearingTheLineBlowsAgain()
{
	FStreet S;
	S.G[S.SideFuse].bClosed = false;
	S.G[S.SideLine].Fault = EFault::Shorted;
	CHECK(S.G.Repair(S.SideFuse) == ERepair::Fixed);
	S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G[S.SideFuse].bClosed);
	CHECK(!S.G.IsLit(S.House6));
	S.G.SetSwitch(S.Switch, false);
	CHECK(S.G.Repair(S.SideLine) == ERepair::Fixed);
	CHECK(S.G.Repair(S.SideFuse) == ERepair::Fixed);
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.LitHouses() == 6);
}

static void FixingAHouseDoesNothingWhileTheLineAboveIsDown()
{
	FStreet S;
	S.G[S.Wire2].Fault = EFault::Broken;
	S.G[S.FuseA].bClosed = false;
	CHECK(S.G.Repair(S.Wire2) == ERepair::Fixed);
	S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G.IsLit(S.House2));
	S.G.SetSwitch(S.Switch, false);
	CHECK(S.G.Repair(S.FuseA) == ERepair::Fixed);
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.G.IsLit(S.House2));
}

static void WorkingWithTheSwitchClosedShocksYou()
{
	FStreet S;
	S.G[S.Wire2].Fault = EFault::Broken;
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.G.Repair(S.Wire2) == ERepair::Shocked);
	CHECK(S.G[S.Wire2].Fault == EFault::Broken); // A shock fixes nothing.
	S.G.SetSwitch(S.Switch, false);
	CHECK(S.G.Repair(S.Wire2) == ERepair::Fixed);
}

static void LineBelowAnOpenFuseIsSafeWhileTheSwitchIsClosed()
{
	FStreet S;
	S.G[S.SideLine].Fault = EFault::Shorted;
	S.G.SetSwitch(S.Switch, true); // Blows the side fuse, main stays on.
	CHECK(!S.G.IsLive(S.SideLine));
	CHECK(S.G.IsLive(S.SideFuse)); // Its top end is still live.
	CHECK(S.G.Repair(S.SideFuse) == ERepair::Shocked);
	CHECK(S.G.Repair(S.SideLine) == ERepair::Fixed);
}

static void GeneratorLightsItsOwnHouseOnly()
{
	FStreet S;
	S.G.SetGenerator(S.House4, true);
	CHECK(S.G.IsLit(S.House4));
	CHECK(S.LitHouses() == 1);
}

static void GeneratorFeedsBackUpTheLineWithTheSwitchOpen()
{
	FStreet S;
	S.G.SetGenerator(S.House4, true);
	CHECK(!S.G[S.Switch].bClosed);
	CHECK(S.G.IsLive(S.TransformerB));
	CHECK(S.G.IsLive(S.MainLine)); // Out through its transformer and fuse, onto the main line.
	CHECK(S.G.IsLive(S.SideLine)); // Down the side line.
	CHECK(S.G.IsLive(S.Wire2));    // And everything else below the open switch.
	S.G[S.FuseA].bClosed = false;
	CHECK(!S.G.IsLive(S.Wire2));   // Only an open fuse or a gap stops it.
	S.G[S.MainLine].Fault = EFault::Broken;
	CHECK(S.G.Repair(S.MainLine) == ERepair::Shocked);
	S.G.SetGenerator(S.House4, false);
	CHECK(S.G.Repair(S.MainLine) == ERepair::Fixed);
}

static void BlownFuseIsLiveUnderneathWhenAGeneratorRuns()
{
	FStreet S;
	S.G[S.FuseB].bClosed = false;
	S.G.SetGenerator(S.House4, true);
	CHECK(!S.G.IsLive(S.MainLine)); // The open fuse keeps it off the main line.
	CHECK(S.G.Repair(S.FuseB) == ERepair::Shocked);
	S.G.SetGenerator(S.House4, false);
	CHECK(S.G.Repair(S.FuseB) == ERepair::Fixed);
}

static void BrokenServiceWireKeepsAGeneratorOffTheLine()
{
	FStreet S;
	S.G[S.Wire2].Fault = EFault::Broken;
	S.G.SetGenerator(S.House2, true);
	CHECK(S.G.IsLive(S.Wire2));
	CHECK(!S.G.IsLive(S.TransformerA));
}

static void RealPowerRuinsARunningGenerator()
{
	FStreet S;
	S.G.SetGenerator(S.House4, true);
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(R.RuinedGenerators.size() == 1 && R.RuinedGenerators[0] == S.House4);
	CHECK(!S.G[S.House4].bGenerator);
	CHECK(S.G.IsLit(S.House4));
}

static void NothingToRepairIsNotAShock()
{
	FStreet S;
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.G.Repair(S.FuseA) == ERepair::NothingWrong);
}

static void GroundsLeftOnTheMainLineTripTheSwitch()
{
	FStreet S;
	CHECK(S.G.Ground(S.MainLine));
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G[S.Switch].bClosed);
	CHECK(R.Opened.size() == 1 && R.Opened[0].Device == S.Switch && R.Opened[0].Cause == S.MainLine);
	S.G.Unground(S.MainLine);
	S.G.SetSwitch(S.Switch, true);
	CHECK(S.LitHouses() == 6);
}

static void GroundsLeftBelowAFuseBlowThatFuse()
{
	FStreet S;
	CHECK(S.G.Ground(S.FuseB)); // Clamped to the bottom of the fuse, so the fuse itself protects it.
	FReport R = S.G.SetSwitch(S.Switch, true);
	CHECK(S.G[S.Switch].bClosed);
	CHECK(!S.G[S.FuseB].bClosed);
	CHECK(R.Opened.size() == 1 && R.Opened[0].Device == S.FuseB && R.Opened[0].Cause == S.FuseB);
	CHECK(S.LitHouses() == 4);
}

static void GroundsCannotGoOnALiveLine()
{
	FStreet S;
	S.G.SetSwitch(S.Switch, true);
	CHECK(!S.G.Ground(S.MainLine));
	CHECK(!S.G[S.MainLine].bGrounded);
	CHECK(S.LitHouses() == 6);
}

static void AGeneratorCannotStartOnAGroundedLine()
{
	FStreet S;
	S.G[S.SideLine].Fault = EFault::Shorted;
	CHECK(S.G.Ground(S.SideLine));
	FReport R = S.G.SetGenerator(S.House6, true);
	CHECK(!S.G[S.House6].bGenerator);
	CHECK(R.StalledGenerators.size() == 1 && R.StalledGenerators[0] == S.House6);
	CHECK(R.RuinedGenerators.empty());
	CHECK(!S.G.IsLive(S.SideLine));
	CHECK(S.G.Repair(S.SideLine) == ERepair::Fixed);
}

static void AGeneratorStartingOnABareLineMakesItLive()
{
	FStreet S;
	S.G[S.SideLine].Fault = EFault::Shorted;
	CHECK(!S.G.IsLive(S.SideLine)); // Tested dead a moment ago.
	S.G.SetGenerator(S.House6, true);
	CHECK(S.G.Repair(S.SideLine) == ERepair::Shocked);
}

static void GroundsOnlyProtectWhatTheyAreConnectedTo()
{
	FStreet S;
	S.G[S.SideFuse].bClosed = false;
	CHECK(S.G.Ground(S.MainLine));
	S.G.SetGenerator(S.House6, true); // On the other side of the blown fuse.
	CHECK(S.G[S.House6].bGenerator);
	CHECK(S.G.IsLive(S.SideLine));
	CHECK(S.G.Repair(S.SideFuse) == ERepair::Shocked);
}

static void OneGroundCoversEveryLineJoinedToIt()
{
	FStreet S;
	CHECK(S.G.Ground(S.MainLine));
	FReport R = S.G.SetGenerator(S.House4, true); // Back through its own transformer and closed fuse.
	CHECK(R.StalledGenerators.size() == 1);
	CHECK(!S.G.IsLive(S.Wire2));
}

int main()
{
	HealthyStreetFollowsTheSwitch();
	BrokenWireDarkensOnlyWhatIsBelowIt();
	ShortOnTheMainLineTripsTheSwitch();
	ShortOnTheSideLineBlowsItsFuseAndSavesTheRest();
	BadTransformerBlowsItsOwnFuse();
	BlownFuseDarkensOnlyWhatIsBelowIt();
	TwoShortsTakeTwoTrips();
	NewFuseBeforeClearingTheLineBlowsAgain();
	FixingAHouseDoesNothingWhileTheLineAboveIsDown();
	WorkingWithTheSwitchClosedShocksYou();
	LineBelowAnOpenFuseIsSafeWhileTheSwitchIsClosed();
	GeneratorLightsItsOwnHouseOnly();
	GeneratorFeedsBackUpTheLineWithTheSwitchOpen();
	BlownFuseIsLiveUnderneathWhenAGeneratorRuns();
	BrokenServiceWireKeepsAGeneratorOffTheLine();
	RealPowerRuinsARunningGenerator();
	NothingToRepairIsNotAShock();
	GroundsLeftOnTheMainLineTripTheSwitch();
	GroundsLeftBelowAFuseBlowThatFuse();
	GroundsCannotGoOnALiveLine();
	AGeneratorCannotStartOnAGroundedLine();
	AGeneratorStartingOnABareLineMakesItLive();
	GroundsOnlyProtectWhatTheyAreConnectedTo();
	OneGroundCoversEveryLineJoinedToIt();
	if (Failures) std::printf("power grid: %d checks failed\n", Failures);
	else std::printf("power grid: ok\n");
	return Failures ? 1 : 0;
}
