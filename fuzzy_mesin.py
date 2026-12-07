import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

def buat_sistem_fuzzy():
    suhu = ctrl.Antecedent(np.arange(0, 50.5, 0.5), 'suhu')
    cahaya = ctrl.Antecedent(np.arange(0, 100.5, 0.5), 'cahaya')
    kecepatan_mesin = ctrl.Consequent(np.arange(0, 45.5, 0.5), 'Kecepatan_Mesin')

    suhu['dingin'] = fuzz.trapmf(suhu.universe, [0, 0, 11, 15])
    suhu['sejuk']  = fuzz.trimf(suhu.universe, [11, 18, 25])
    suhu['normal'] = fuzz.trimf(suhu.universe, [21, 25.5, 30])
    suhu['hangat'] = fuzz.trimf(suhu.universe, [28, 34, 40])
    suhu['panas']  = fuzz.trapmf(suhu.universe, [36, 40, 50, 50])

    cahaya['gelap']  = fuzz.trapmf(cahaya.universe, [0, 0, 31, 35])
    cahaya['normal'] = fuzz.trimf(cahaya.universe, [31, 58, 85])
    cahaya['terang'] = fuzz.trapmf(cahaya.universe, [81, 85, 100, 100])

    kecepatan_mesin['lambat'] = fuzz.trapmf(kecepatan_mesin.universe, [0, 0, 11, 15])
    kecepatan_mesin['sedang'] = fuzz.trimf(kecepatan_mesin.universe, [11, 16, 21])
    kecepatan_mesin['cepat']  = fuzz.trapmf(kecepatan_mesin.universe, [19, 21, 45, 45])

    rules = [
        ctrl.Rule(suhu['dingin'] & cahaya['gelap'],  kecepatan_mesin['lambat']),
        ctrl.Rule(suhu['dingin'] & cahaya['normal'], kecepatan_mesin['lambat']),
        ctrl.Rule(suhu['dingin'] & cahaya['terang'], kecepatan_mesin['lambat']),
        ctrl.Rule(suhu['sejuk']  & cahaya['gelap'],  kecepatan_mesin['lambat']),
        ctrl.Rule(suhu['sejuk']  & cahaya['normal'], kecepatan_mesin['lambat']),
        ctrl.Rule(suhu['sejuk']  & cahaya['terang'], kecepatan_mesin['sedang']),
        ctrl.Rule(suhu['normal'] & cahaya['gelap'],  kecepatan_mesin['sedang']),
        ctrl.Rule(suhu['normal'] & cahaya['normal'], kecepatan_mesin['sedang']),
        ctrl.Rule(suhu['normal'] & cahaya['terang'], kecepatan_mesin['sedang']),
        ctrl.Rule(suhu['hangat'] & cahaya['gelap'],  kecepatan_mesin['sedang']),
        ctrl.Rule(suhu['hangat'] & cahaya['normal'], kecepatan_mesin['cepat']),
        ctrl.Rule(suhu['hangat'] & cahaya['terang'], kecepatan_mesin['cepat']),
        ctrl.Rule(suhu['panas']  & cahaya['gelap'],  kecepatan_mesin['cepat']),
        ctrl.Rule(suhu['panas']  & cahaya['normal'], kecepatan_mesin['cepat']),
        ctrl.Rule(suhu['panas']  & cahaya['terang'], kecepatan_mesin['cepat']),
    ]

    sistem_kontrol = ctrl.ControlSystem(rules)
    return sistem_kontrol, suhu, cahaya, kecepatan_mesin

def ambil_kategori_dominan(variabel, nilai):
    derajat = {}
    for label in variabel.terms:
        derajat[label] = fuzz.interp_membership(variabel.universe, variabel[label].mf, nilai)
    kategori_tertinggi = max(derajat, key=derajat.get)
    return kategori_tertinggi.capitalize()

def hitung_kecepatan_lengkap(nilai_suhu, nilai_cahaya):
    sistem_kontrol, suhu, cahaya, kecepatan_mesin = buat_sistem_fuzzy()
    simulasi = ctrl.ControlSystemSimulation(sistem_kontrol)
    
    simulasi.input['suhu'] = nilai_suhu
    simulasi.input['cahaya'] = nilai_cahaya
    simulasi.compute()
    
    hasil_kecepatan = simulasi.output['Kecepatan_Mesin']
    
    label_suhu = ambil_kategori_dominan(suhu, nilai_suhu)
    label_cahaya = ambil_kategori_dominan(cahaya, nilai_cahaya)
    label_kecepatan = ambil_kategori_dominan(kecepatan_mesin, hasil_kecepatan)
    
    return hasil_kecepatan, label_suhu, label_cahaya, label_kecepatan
