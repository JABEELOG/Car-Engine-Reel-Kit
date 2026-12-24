"""timing of the studio scenes (ep 18), tied to the spoken words: shared by guide.py, gposes.py, avg.py, overlay.py"""
import math, json, os
_B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build"); NF = json.load(open(os.path.join(_B, "timeline.json"), encoding="utf-8"))["frames"] * 2; TT = NF / 60
cl = lambda x: max(0., min(1., x))
def sm(t, a, b): x = cl((t - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def s2(t, a, b): x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x)
def eo(t, a, b): x = cl((t - a) / (b - a)); return 1 - (1 - x) ** 3
def back(t, a, b, c=1.7): x = cl((t - a) / (b - a)); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2 if x > 0 else 0
T_0, T_DV, T_IN, T_CT = 19.95, 23.40, 23.98, 24.72                # car, dive, inside the pipe, cut-open exhaust
T_MU, T_FL, T_BR, T_TG, T_TU, T_GO = 24.86, 27.86, 30.18, 30.60, 32.02, 33.04   # muffler, flies on, brakes, swears, "tubo na lang", goes on
T_CY, T_VA, T_BM = 33.70, 34.34, 34.97                            # cylinder head, past the valve, bang
T_GN, T_HC, T_HD = 39.00, 40.24, 41.62                            # healthy one drops in, honeycomb, thousands of holes
T_MT, T_PT, T_PD, T_RH, T_MM = 43.46, 44.56, 45.34, 46.05, 46.80  # coating, platinum, palladium, rhodium
T_GS, T_CO, T_HX, T_NX, T_OU, T_N2, T_WA, T_C2 = 50.12, 51.20, 52.55, 54.50, 55.75, 57.70, 58.62, 59.98
T_HB, T_LS, T_AM = 61.42, 62.42, 64.12                            # side by side, straight out, no smell
T_SE, T_BT, T_NO, T_SG, T_CH = 72.72, 74.72, 75.84, 77.22, 78.90  # sensor, guard, converter gone, tells the computer, gossip
SHE = [("kotse", T_0, T_IN), ("tubo", T_IN, T_CT), ("putol", T_CT, T_CY), ("makina", T_CY, T_GN), ("ganito", T_GN, T_HC), ("bahay", T_HC, T_MT), ("metal", T_MT, 48.0), ("gas", T_GS, T_HB), ("hambing", T_HB, T_AM), ("amoy", T_AM, 67.0), ("sensor", T_SE, 80.35)]
RG = [(T_0, 48.0), (T_GS, 67.0), (T_SE, 80.35)]; IN = [a for _, a, _ in SHE]; D1 = D1X = -9; T_TW = T_UP = T_BO = T_WP = T_CK = -9
FINE = [(T_DV + .2, T_CT + .28), (T_FL + .1, T_FL + .5), (T_BR - .5, T_BR + .1), (T_GO + .1, T_CY + .1), (T_VA - .06, T_VA + .24), (T_BM - .02, T_BM + .25), (T_GN, T_GN + .16), (T_HC, T_HC + .2), (T_MT, T_MT + .2), (T_GS, T_GS + .16), (T_LS + .1, T_LS + .6), (T_SE, T_SE + .2)]
FAST = [(T_0, T_0 + .6), (T_DV, T_CT + .3), (T_FL, T_BR + .4), (T_GO, T_CY + .2), (T_VA - .1, T_VA + .4), (T_BM, T_BM + .6), (T_GN, T_GN + .5), (T_HC, T_HC + .4), (T_HD, T_HD + .5), (T_MT, T_MT + .4), (T_OU - .1, T_OU + .9), (T_GS, T_GS + .4), (T_HB, T_HB + .3), (T_LS, T_LS + 1.0), (T_SE, T_SE + .4), (T_NO, T_NO + .4)]
def nsub(f): t = f / 60; return 6 if any(a <= t < b for a, b in FINE) else 3 if any(a <= t < b for a, b in FAST) else 1
FR = [f for f in range(NF) if any(a <= f / 60 < b for a, b in RG)]
if __name__ == "__main__": print(NF, len(FR), sum(map(nsub, FR)), "renders")
