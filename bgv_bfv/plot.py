from math import *

N = 2 ** 15 # 2^15 now
gaussian_std0 = 3.19
key_std0 = sqrt(2/3)
uni_std0 = sqrt(1/12) # [-1/2, 1/2]
t = 65537 # ptm

L = 32

def log2factorial(k):
    log2factorial = 0
    for i in range(1, k + 1):
        if i == 1:
            log2factorial = log2(i)
        else:
            log2factorial += log2(i)
    return log2factorial

def get_log2std0():
    bgv_std0_indep = []
    bgv_std0_dep = []
    bfv_std0_indep = []
    bfv_std0_dep = []

    for k in range(1, L + 1):
        # BGV indep
        var = 2 * k * log2(t) + (2*k-1) * log2(N) + log2factorial(k+1) + 2 * k * log2(key_std0 * gaussian_std0)
        # actually stderr...
        bgv_std0_indep.append(var * 0.5)

        # BGV dep
        var = 2 * k * log2(t) + (2*k-1) * log2(N) + log2factorial(k+1) + log2factorial(k)  + 2 * k * log2(key_std0 * gaussian_std0)
        bgv_std0_dep.append(var * 0.5)

        # BFV indep
        var = log2(4) + 2 * (k-1) * log2(t) + (2*k-1) * log2(N) + log2factorial(k) + 2 * log2(gaussian_std0) + 2 * k * log2(key_std0) + (2 * k - 2) * log2(uni_std0)
        bfv_std0_indep.append(var * 0.5)

        # BFV indep
        var = log2(2) + 2 * (k-1) * log2(t) + (2*k-1) * log2(N) + log2factorial(k) + log2factorial(k-1) + 2 * log2(gaussian_std0) + 2 * k * log2(key_std0) + (2 * k - 2) * log2(uni_std0)
        bfv_std0_dep.append(var * 0.5)

    log2std0 = {
        "indep_32_bgv": bgv_std0_indep,
        "dep_32_bgv": bgv_std0_dep,
        "indep_32_bfv": bfv_std0_indep,
        "dep_32_bfv": bfv_std0_dep
    }
    return log2std0

log2std0 = get_log2std0()

def kpz21_bfv():
    deltaN = 2 * sqrt(N)
    Berr = 6 * gaussian_std0
    Bkey = 1
    Vnorm = (1. + 2. * deltaN * Bkey) * Berr

    bound = [Vnorm]

    for k in range(2, L + 1):
        # Formula 10 of KPZ21
        b = (4 + deltaN) * (bound[k-1-1] + Vnorm) * deltaN * t/ 2 + (1 + deltaN * Bkey + (deltaN*Bkey)**2)/2
        bound.append(b)

    logBound = [log2(b) for b in bound]

    return logBound

def kpz21_bfv_deltaMS():
    # deltaMS is introduced in https://github.com/openfheorg/openfhe-development/pull/1007
    deltaN = 2 * sqrt(N)
    # for uni * uni and s * s when first encountered
    deltaMS = 4 * sqrt(N)
    Berr = 6 * gaussian_std0
    Bkey = 1
    Vnorm = (1. + 2. * deltaN * Bkey) * Berr

    bound = [Vnorm]

    for k in range(2, L + 1):
        # Formula 10 of KPZ21 with deltaMS
        b = (4 + deltaMS) * (bound[k-1-1] + Vnorm) * deltaN * t/ 2 + (1 + deltaN * Bkey + deltaMS * Bkey * deltaN * Bkey)/2
        bound.append(b)

    logBound = [log2(b) for b in bound]

    return logBound

def openfhe_bfv():
    deltaN = 2 * sqrt(N)
    C1 = deltaN * deltaN * t
    Berr = 6 * gaussian_std0
    Bkey = 1
    Vnorm = (1. + 2. * deltaN * Bkey) * Berr

    bound = [log2(Vnorm)]

    for k in range(2, L + 1):
        # After Formula 10 of KPZ21
        # https://github.com/openfheorg/openfhe-development/blob/02a8e9c76c3e2eff53392530199c63e4da53eb65/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L260-L264
        b = (k -1 - 1) * log2(C1) + log2(C1 * Vnorm)
        bound.append(b)

    return bound

def openfhe_bfv_deltaMS():
    deltaN = 2 * sqrt(N)
    deltaMS = 4 * sqrt(N)
    C1 = deltaN * deltaMS * t
    Berr = 6 * gaussian_std0
    Bkey = 1
    Vnorm = (1. + 2. * deltaN * Bkey) * Berr

    bound = [log2(Vnorm)]

    for k in range(2, L + 1):
        # After Formula 10 of KPZ21 with deltaMS
        # https://github.com/openfheorg/openfhe-development/blob/02a8e9c76c3e2eff53392530199c63e4da53eb65/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L260-L264
        # https://github.com/openfheorg/openfhe-development/pull/1007
        b = (k -1 - 1) * log2(C1) + log2(C1 * Vnorm)
        bound.append(b)

    return bound

kpz21_bound = kpz21_bfv()
kpz21_bound_deltaMS = kpz21_bfv_deltaMS()
openfhe_bound = openfhe_bfv()
openfhe_bound_deltaMS = openfhe_bfv_deltaMS()

kL = 0

def bfv_bound_foxh():
    global kL

    #Bindep2 = [10.579983977300628, 64.02885824041394, 328.04222855105616, 1530.1743828001563, 6705.747856852841, 28081.089613042404, 113533.56860665094, 446190.90609437716, 1712524.809080471, 6440673.446832323, 23794617.681913998, 86514136.12363733, 310007385.93240863, 1095991217.0919106, 3826111518.249137, 13197916197.940775, 45005510914.44942, 151775127340.59464, 506323760159.52673, 1671208049820.5046, 5458307841155.945, 17641478022831.902, 56423775738731.04, 178574549765093.06, 559201590435286.94, 1732417100019427.8, 5308835887039438.0, 1.608869980901482e+16, 4.820747846631033e+16, 1.4277820647404782e+17, 4.1786010928949536e+17]
    #Bindep3 = [18.342162579430042, 184.42277581539346, 1529.2200983699263, 11329.382948833336, 77733.048464707, 503925.5275041435, 3125730.3547259057, 18709412.43983929, 108725463.56575426, 616200182.2744579, 3417643761.81243, 18600107245.772728, 99545105466.90015, 524801405812.8026, 2729354480197.233, 14019367722086.926, 71191878883962.16, 357708162488926.3, 1779638398755389.8, 8772075826205898.0, 4.286141005255458e+16, 2.0769134757330877e+17, 9.98449465356822e+17, 4.76359398386963e+18, 2.256161295088015e+19, 1.0610632988552107e+20, 4.956128320241729e+20, 2.2996166603776126e+21, 1.0601084193923301e+22, 4.856096945121434e+22, 2.210640107895142e+23]
    Bindep2 = [10.579983977300628, 64.02885824041394, 553.2287785125701, 5185.397143812252, 50429.93867492438, 500648.874268041, 5034301.690774154, 51056128.05999352, 520877882.1428447, 5336765752.577916, 54850766847.39095, 565071109111.5657, 5831600121539.259, 60262808274351.125, 623369864197308.6, 6453082572163339.0, 6.683863533873106e+16, 6.925619291595779e+17, 7.178036356705137e+18, 7.44088301079983e+19, 7.713989813772949e+20, 7.997235261115281e+21, 8.290535054930838e+22, 8.593833956772733e+23, 8.907099515084338e+24, 9.230317173874715e+25, 9.56348641284178e+26, 9.906617667285696e+27, 1.0259729844302634e+29, 1.0622848299777294e+30, 1.0996003175005062e+31]
    Bindep3 = [18.342162579430042, 184.42277581539346, 2713.702874977896, 43506.933735470026, 725795.6230776489, 12386578.408620898, 214497674.26434702, 3751931458.707024, 66106104509.461266, 1171098716024.826, 20833788420297.83, 371858840586156.75, 6654834711642753.0, 1.1935197207139616e+17, 2.1443128389116682e+18, 3.8581724571122115e+19, 6.950327114637434e+20, 1.2533551472432858e+22, 2.2621370394577843e+23, 4.085847051074759e+24, 7.384410140190224e+25, 1.3353026455788596e+27, 2.4156813267431267e+28, 4.371862284582249e+29, 7.914713658486143e+30, 1.4332577175134182e+32, 2.5960618592886217e+33, 4.703175558170296e+34, 8.521941319078161e+35, 1.5443460449067317e+37, 2.798971417938029e+38]
    res = {16: [6.291145716703077, 23.879565617528446, 125.29494076998819, 708.055173926488, 4132.236171336453, 24527.936573531686, 147025.57840803222, 886562.2286900108, 5365666.305048203, 32547393.834975976, 197687308.13399512, 1201526180.2797697, 7304406758.073656, 44401226090.23002, 269812801676.69736, 1638754559097.431, 9947056897370.703, 60334308533146.62, 365673398266432.6, 2214419215113804.5, 1.3398245530322872e+16, 8.099280272289738e+16, 4.891563351464242e+17, 2.951527436059538e+18, 1.7792671033562132e+19, 1.0715924628137103e+20, 6.447816300681033e+20, 3.87606938358727e+21, 2.3279224581092528e+22, 1.3968391624928354e+23, 8.373915342668389e+23, 5.015551956410486e+24], 20: [7.728895777933416, 35.23237193938222, 225.13163487480605, 1554.5406746449082, 11109.688729556012, 80890.20808148842, 595601.2633018558, 4416955.436720615, 32911566.176469862, 246016083.72773024, 1842981338.8898888, 13826459774.688934, 103827541435.47888, 780125095712.8644, 5863352418623.496, 44072453614321.23, 331252189413809.3, 2489242750725253.0, 1.870041773221558e+16, 1.4043605717915582e+17, 1.0542022508220607e+18, 7.909835562060833e+18, 5.931898468804851e+19, 4.446217098842709e+20, 3.3308036190528314e+21, 2.4938005241385437e+22, 1.8660505920588578e+23, 1.3955014176747563e+24, 1.0429888020706424e+25, 7.790580194816084e+25, 5.8156711727073106e+26, 4.3387987731055515e+27], 24: [9.1575945225544, 48.621095116478955, 365.61596230316115, 2977.6286357832773, 25135.469773599187, 216415.9872218124, 1886091.5515435815, 16568799.019346626, 146346303.54402038, 1297577830.1906395, 11536470770.948324, 102770683651.10954, 916818558454.0696, 8187267413603.785, 73164945132365.66, 654144702551532.5, 5850221328765051.0, 5.232827661757633e+16, 4.680767667813704e+17, 4.1867305116779796e+18, 3.744369130827922e+19, 3.348131883640919e+20, 2.993133293294957e+21, 2.6750529166829836e+22, 2.3900548134582142e+23, 2.1347223638701933e+24, 1.9060047118912888e+25, 1.701172154010459e+26, 1.5177785180972782e+27, 1.35362908587895e+28, 1.206752975172345e+29, 1.0753791593139605e+30], 28: [10.579983977300628, 64.02885824041394, 553.2287785125701, 5185.397143812252, 50429.93867492438, 500648.874268041, 5034301.690774154, 51056128.05999352, 520877882.1428447, 5336765752.577916, 54850766847.39095, 565071109111.5657, 5831600121539.259, 60262808274351.125, 623369864197308.6, 6453082572163339.0, 6.683863533873106e+16, 6.925619291595779e+17, 7.178036356705137e+18, 7.44088301079983e+19, 7.713989813772949e+20, 7.997235261115281e+21, 8.290535054930838e+22, 8.593833956772733e+23, 8.907099515084338e+24, 9.230317173874715e+25, 9.56348641284178e+26, 9.906617667285696e+27, 1.0259729844302634e+29, 1.0622848299777294e+30, 1.0996003175005062e+31, 1.1379228016598403e+32], 32: [11.997716444263471, 81.44320867446031, 794.4068124518025, 8416.119538767733, 92588.25991581225, 1040408.7410787486, 11847630.03461595, 136128099.49418887, 1574005515.7948618, 18283685824.45119, 213115098556.72748, 2490574723479.9883, 29164772333973.06, 342054956101299.8, 4016634380915100.5, 4.72108650494512e+16, 5.553202500105041e+17, 6.535728957574192e+18, 7.695461534539171e+19, 9.063949483335983e+20, 1.0678323186614986e+22, 1.2582265367340669e+23, 1.4827150248208842e+24, 1.7473379100633726e+25, 2.059194545756012e+26, 2.426626888675221e+27, 2.859434276732333e+28, 3.36912491374365e+29, 3.9692102564565366e+30, 4.675549533901658e+31, 5.50675283472859e+32, 6.484652602364656e+33], 36: [13.4118666938502, 100.85456689638151, 1095.5533071592135, 12938.089118985667, 158764.23470706414, 1990888.2516753192, 25309924.99465306, 324764681.70877945, 4194842901.3320603, 54447054586.14517, 709296248098.4738, 9266342961186.658, 121324287831184.89, 1591270697206627.5, 2.08998272767841e+16, 2.7480399705783747e+17, 3.6165096317726454e+18, 4.762838557233134e+19, 6.276096951148051e+20, 8.273897074448665e+21, 1.0911520207512006e+23, 1.4393954436179733e+24, 1.8991768626652104e+25, 2.506204116822425e+26, 3.3075947858177236e+27, 4.3655120813684825e+28, 5.761955778941555e+29, 7.605073901436662e+30, 1.0037476262848022e+32, 1.3247182663214296e+33, 1.7482037867032693e+34, 2.3068687418042795e+35]}
    kL = len(res[16])

    sigma1 = sqrt(N * 3.2 * N * (2/3))
    sigma2 = sqrt(N * 2/3 * N * t * t / 12)
    sigmas = [sigma1]
    for k in range(1, kL):
        sigmas.append(sigma2 * sigmas[k-1])

    log2sigmas = [log2(s) for s in sigmas]
    
    log2Res = {key: [log2(v * s) -log2(sqrt(N)) for v, s in zip(value, sigmas[:len(value)])] for key, value in res.items()}
    
    log2Bindep2 = [log2(b * s) for b, s in zip(Bindep2, sigmas[:len(Bindep2)])]
    log2Bindep3 = [log2(b * s) for b, s in zip(Bindep3, sigmas[:len(Bindep3)])]
    #log2Bdep2 = [log2(b * s) for b, s in zip(Bdep2, sigmas[:len(Bdep2)])]
    #log2Bdep3 = [log2(b * s) for b, s in zip(Bdep3, sigmas[:len(Bdep3)])]
    #log2Bcanon = [log2(Bindep[0] ** (i + 1) * s) - log2(sqrt(N)) for i, s in enumerate(sigmas)]
    #log2Bdep = [log2(b * s) for b, s in zip(Bdep, sigmas)]
    #log2BtotalIndep = [log2(b * s) for b, s in zip(BtotalIndep, sigmas)]
    #log2canonB = [log2(b * s) for b, s in zip(canonB, sigmas)]
    #return log2Bindep2, log2Bindep3
    return log2sigmas, log2Res

#foxh_bound, foxh20_bound = bfv_bound_foxh()
log2sigmas, foxh_bounds = bfv_bound_foxh()

def read_log(filename):
    array = []
    with open(filename, "r") as f:
        for line in f:
            if "] = " in line:
                array.append(float(line.split(" ")[-1].strip()))
    return array

logs = [
    "dep_32_bgv",
    "indep_32_bgv",
    "dep_32_bfv",
    "indep_32_bfv",
]

def log_to_filename(name, test):
    return f"data/mult_seq_{name}_logN15_{test}.log"

def read_log_for_test(test):
    log_array = {}
    for log in logs:
        log_array[log] = read_log(log_to_filename(log, test))
    return log_array

log_arrays = {}

log_arrays[1] = read_log_for_test("1")
log_arrays[100] = read_log_for_test("100")
log_arrays[1000] = read_log_for_test("1000")
log_arrays[10000] = read_log_for_test("10000")
log_arrays[60000] = read_log_for_test("60000")

L = 32

# plot the 64 cases for indep and dep

import matplotlib.pyplot as plt
import scienceplots

plt.rcParams.update({
    'text.usetex': True,        # 使用LaTeX渲染文本
    # 'font.family': 'serif',      # 衬线字体
    # 'font.serif': ['T1'],    # Times字体
    'font.size': 8,             # 基础字号(正文是9pt)
    'axes.labelsize': 8,        # 轴标签字号
    'axes.titlesize': 8,        # 标题字号
    'xtick.labelsize': 7,       # x轴刻度字号
    'ytick.labelsize': 7,       # y轴刻度字号
    'legend.fontsize': 7,       # 图例字号
    'lines.linewidth': 1,       # 线宽
    'lines.markersize': 4,      # 标记大小
    'axes.linewidth': 0.5,      # 轴线宽度
    'xtick.major.width': 0.5,   # x轴主刻度宽度
    'ytick.major.width': 0.5,   # y轴主刻度宽度
    'hatch.linewidth': 0.3      # 填充图案线宽
})
plt.style.use(["science"])

x = list(range(1, L+1))
zero = [0] * L
diff_normal = [log2(6)] * L

count_to_name = {
    1: "1 Test",
    100: "100 Tests",
    1000: "1k Tests",
    10000: "10k Tests",
    60000: "60k Tests",
    100000: "100k Tests",
    300000: "300k Tests"
}

def plot_bound():
    for log in logs:
        #base = log2std0[log]
        #base = log_arrays[1][log]
        #base = log2sigmas
        base = foxh_bounds[16]

        # plot the heavy-tailness
        plt.clf()
        plt.plot(x, zero, 'k--', label="StdErr")
        plt.plot(x, diff_normal, ':', label="Gaussian Bound")
        for test in [1, 100, 1000, 10000, 60000]:
            line = log_arrays[test][log]
            bound_diff = [line[i] - base[i] for i in range(L)]
            plt.plot(x, bound_diff, '-', label=f"Max Noise ({count_to_name[test]})")
        

        #bound_diff_foxh = [foxh_bound[i] - base[i] for i in range(len(foxh_bound))]
        for key in foxh_bounds:
            bound_diff_foxh = [foxh_bounds[key][i] - base[i] for i in range(len(foxh_bounds[key]))]
            plt.plot(x[:kL], bound_diff_foxh, '-.', label=f"FoxH -{key} Bound")
        #bound_diff_foxh20 = [foxh20_bound[i] - base[i] for i in range(len(foxh20_bound))]
        #plt.plot(x[:kL], bound_diff_foxh, '-.', label="FoxH -28 Bound")
        #plt.plot(x[:kL], bound_diff_foxh, '-.', label="FoxH -28 Bound")

        plt.legend()
        plt.xlabel('\\#Mult')
        plt.ylabel('$\\log_2(v) - \\log_2(\\sigma)$')
        plt.savefig(f"figure/{log}.eps", format='eps', bbox_inches='tight', pad_inches=0.02)

        if "bfv" in log:
            plt.clf()
            plt.plot(x, zero, 'k--', label="StdErr")
            plt.plot(x, diff_normal, ':', label="Gaussian Bound")

            bound_diff_kpz21 = [kpz21_bound[i] - base[i] for i in range(L)]
            bound_diff_kpz21_deltaMS = [kpz21_bound_deltaMS[i] - base[i] for i in range(L)]
            bound_diff_openfhe = [openfhe_bound[i] - base[i] for i in range(L)]
            bound_diff_openfhe_deltaMS = [openfhe_bound_deltaMS[i] - base[i] for i in range(L)]
            plt.plot(x, bound_diff_kpz21, '--', label="KPZ21 Bound")
            plt.plot(x[:kL], bound_diff_foxh, '-.', label="FoxH Bound")
            #plt.plot(x[:kL], bound_diff_canon, ':', label="Canonical Bound")
            #plt.plot(x, bound_diff_openfhe, '--', label="OpenFHE Bound")

            test = 60000
            line = log_arrays[test][log]
            bound_diff = [line[i] - base[i] for i in range(L)]
            plt.plot(x, bound_diff, '-', label=f"Max Noise ({count_to_name[test]})")

            #plt.plot(x, bound_diff_kpz21_deltaMS, '-.', label="KPZ21 Bound w/ $4\\sqrt{N}$")
            #plt.plot(x, bound_diff_openfhe_deltaMS, '-.', label="OpenFHE Bound w/ $4\\sqrt{N}$")

            # plt.ylim(-20, 85)

            plt.legend()
            plt.xlabel('\\#Mult')
            plt.ylabel('$\\log_2(v) - \\log_2(\\sigma)$')
            plt.savefig(f"figure/{log}_openfhe.eps", format='eps', bbox_inches='tight', pad_inches=0.02)

plot_bound()
