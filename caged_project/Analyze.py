import polars as pl
import os

class Analyze:
    
    def __init__(self):
        self.curated_folder = "./caged_project/CURATED/"
        if not os.path.exists('./caged_project/RESULTS/'): os.makedirs('./caged_project/RESULTS/')
        self.files = os.listdir(self.curated_folder)
        self.movall_files = [os.path.join(self.curated_folder, file) for file in self.files]
        self.level_education_mapping = {
            1:	'Analfabeto',
            2:	'Até 5ª Incompleto',
            3:	'5ª Completo Fundamental',
            4:	'6ª a 9ª Fundamental',
            5:	'Fundamental Completo',
            6:	'Médio Incompleto',
            7:	'Médio Completo',
            8:	'Superior Incompleto',
            9:	'Superior Completo',
            10:	'Mestrado',
            11:	'Doutorado',
            80:	'Pós-Graduação completa',
            99:	'Não Identificado',
        }
        self.mov_mapping = {
            10: 'Admissão',
            20: 'Admissão',
            25: 'Admissão',
            31: 'Demissão',
            32: 'Demissão',
            33: 'Demissão',
            35: 'Admissão',
            40: 'Demissão',
            43: 'Demissão',
            45: 'Demissão',
            50: 'Demissão',
            60: 'Demissão',
            80: 'Demissão',
            90: 'Demissão',
            98: 'Demissão',
            70: 'Admissão',
            97: 'Admissão',
            99: 'Não Identificado'
        }
        self.race_mapping = {
            1: 'Branca',
            2: 'Preta',
            3: 'Parda',
            4: 'Amarela',
            5: 'Indígena',
            6: 'Não informada',
            9: 'Não Identificado'
        }
        self.uf =  {
            11: "Norte",
            12: "Norte",
            13: "Norte",
            14: "Norte",
            15: "Norte",
            16: "Norte",
            17: "Norte",
            21: "Nordeste",
            22: "Nordeste",
            23: "Nordeste",
            24: "Nordeste",
            25: "Nordeste",
            26: "Nordeste",
            27: "Nordeste",
            28: "Nordeste",
            29: "Nordeste",
            31: "Sudeste",
            32: "Sudeste",
            33: "Sudeste",
            35: "Sudeste",
            41: "Sul",
            42: "Sul",
            43: "Sul",
            50: "Centro-Oeste",
            51: "Centro-Oeste",
            52: "Centro-Oeste",
            53: "Centro-Oeste",
            99: "Não identificado"
        }
        self.df = pl.scan_csv(self.movall_files, separator=';').with_columns(
            pl.col('tipomovimentação').replace_strict(
                old=pl.Series(self.mov_mapping.keys()), new=pl.Series(self.mov_mapping.values()),
                default='Não Identificado'
            ).alias('tipomovimentação'),
            pl.col('uf').replace_strict(
                old=pl.Series(self.uf.keys()), new=pl.Series(self.uf.values()),
                default='Não Identificado'
            ).alias('uf')
        )
    
    def analyze_age(self):
        if os.path.exists('./caged_project/RESULTS/generations.csv'):
            return
        age_df = self.df.with_columns(
            pl.when(pl.col("idade").is_between(0,11)).then(pl.lit("Alpha"))
            .when(pl.col("idade").is_between(12,27)).then(pl.lit("Z"))
            .when(pl.col("idade").is_between(28,43)).then(pl.lit("Millennials"))
            .when(pl.col("idade").is_between(44,59)).then(pl.lit("X"))
            .when(pl.col("idade").is_between(60,78)).then(pl.lit("Boomers"))
            .when(pl.col("idade").is_between(79,95)).then(pl.lit("Geração Silenciosa"))
            .otherwise(pl.lit("Mais velhos que 95")).alias("geração")
        )
        generations = age_df.drop("idade")
        generations_geral = generations.group_by(['geração', 'tipomovimentação',]).agg(
            pl.len().alias('quantidade')
        )
        generations_uf = generations.group_by(['geração', 'tipomovimentação', 'uf']).agg(
            pl.len().alias('quantidade')
        )
        
        generations_geral.collect().write_csv('./caged_project/RESULTS/generations_general.csv')
        generations_uf.collect().write_csv('./caged_project/RESULTS/generations_uf.csv')
    
    def analyze_education_level(self):
        if os.path.exists('./caged_project/RESULTS/education_level.csv'):
            return
        education_level = self.df.with_columns(
            pl.col('graudeinstrução').replace_strict(
                old=pl.Series(self.level_education_mapping.keys()), new=pl.Series(self.level_education_mapping.values()), 
                default='Não Identificado'
            ).alias('graudeinstrução'),
        )
        education_level_general = education_level.group_by(['graudeinstrução', 'tipomovimentação']).agg(
            pl.len().alias('quantidade')
        )
        education_level_uf = education_level.group_by(['graudeinstrução', 'tipomovimentação', 'uf']).agg(
            pl.len().alias('quantidade')
        )
        education_level_general.collect().write_csv('./caged_project/RESULTS/education_level_general.csv', separator=';')
        education_level_uf.collect().write_csv('./caged_project/RESULTS/education_level_uf.csv', separator=';')

    def analyze_race(self):
        if os.path.exists('./caged_project/RESULTS/race.csv'):
            return
        race = self.df.with_columns(
            pl.col('raçacor').replace_strict(
                old=pl.Series(self.race_mapping.keys()), new=pl.Series(self.race_mapping.values()),
                default='Não Identificado'
            ).alias('raçacor')
        )
        race_general = race.group_by(['raçacor', 'tipomovimentação']).agg(
            pl.len().alias('quantidade')
        )
        race_uf = race.group_by(['raçacor', 'tipomovimentação', 'uf']).agg(
            pl.len().alias('quantidade')
        )
        race_general.collect().write_csv('./caged_project/RESULTS/race_general.csv', separator=';')
        race_uf.collect().write_csv('./caged_project/RESULTS/race_uf.csv', separator=';')
    
if __name__ == "__main__":
    analyze = Analyze()
    analyze.analyze_education_level()
    analyze.analyze_age()
    analyze.analyze_race()