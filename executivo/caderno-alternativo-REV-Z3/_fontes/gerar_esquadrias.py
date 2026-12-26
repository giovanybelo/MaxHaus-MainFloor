# -*- coding: utf-8 -*-
"""Prancha de esquadrias avulsa (CA-07), para envio a fornecedores. Uso: python3 gerar_esquadrias.py [pasta_saida]"""
import sys
from base import *
from desenhos import REVS
import esquadrias

OUT = sys.argv[1] if len(sys.argv) > 1 else '..'
F = Folha('CA', 'Prancha de esquadrias · REV. Z3 EXECUTIVO FINAL', 1, REVS)
esquadrias.prancha(F, '07')
F.salvar(os.path.join(OUT, 'MaxHaus81_Esquadrias_CA-07_REV-Z3.dxf'))
