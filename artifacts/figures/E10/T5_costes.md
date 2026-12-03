| etapa   | proceso                                                 | minutos   | USD   |
|:--------|:--------------------------------------------------------|:----------|:------|
| E02     | Segmentación SaT de XL-Sum (2.5b)                       | 9,9       | 0,094 |
| E04     | PoC de B: carga de Qwen, pruebas y piloto (3.1c–3.1e)   | 6,0       | 0,057 |
| E05     | Entrenamiento de B1, 8 épocas (3.2d)                    | 7,3       | 0,070 |
| E06     | Entrenamiento de A, 5 épocas (3.3c)                     | 10,8      | 0,103 |
| E07     | Pasadas de dev de B y C, k ∈ {4, 8, 16} (3.4c–3.4d)     | 82,0      | 0,779 |
| E08     | B5 sobre dev y XL-Sum val (3.5d) y B1 en val (3.5c)     | 6,3       | 0,060 |
| E09     | B1 en CheckThat! test y MBBMD (4.2d)                    | 0,1       | 0,001 |
| E09     | A, B y C en WNC test (4.2e)                             | 41,4      | 0,393 |
| E09     | A, B y C en MBBMD (4.2f)                                | 90,1      | 0,856 |
| E09     | B5 en WNC test y MBBMD (4.2g)                           | 6,0       | 0,057 |
| E09     | B1 en las 127.125 candidatas de XL-Sum test (4.2a)      | 2,3       | 0,021 |
| E09     | XL-Sum integrado: B y C en 25 SUBJ y B5 (4.2h–4.2i)     | 1,1       | 0,011 |
| total   | cómputo pesado (GPU RTX PRO 4000 Blackwell, 0,57 USD/h) | 263,4     | 2,50  |
