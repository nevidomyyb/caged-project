from time import time
import os
import polars as pl
import gc

class CuratedLayer():
    
    def __init__(self):
        self.curated_layer_base_dir = './caged_project/CURATED/'
        
        if not os.path.exists(self.curated_layer_base_dir): os.makedirs(self.curated_layer_base_dir)
        self.columns = [
            "competênciamov", "região", "uf", "município", "saldomovimentação", "graudeinstrução",
            "idade", "raçacor", "sexo", "tipomovimentação", "tipodeficiência", "salário", "competênciadec",
            "competênciaexc", "indicadordeexclusão", "indicadorforadoprazo"        
        ]
        
    def format_salary(self, df: pl.DataFrame):
        return df.with_columns(
            pl.col('salário')
            .str.replace(",", ".")
            .cast(pl.Float64, strict=False)
            .fill_null(0.0)
        )
        
    def create_year_movall(self, year: str):
        if os.path.exists(os.path.join(self.curated_layer_base_dir, f"MOVALL{year}.txt")):
            print(f"File MOVALL for {year} already exists.")
            return
        mov_df = pl.scan_csv(f"./caged_project/STAGED/GROUPED/MOV/CAGEDMOV{year}.txt", separator=';', null_values=[""])
        exc_df = pl.scan_csv(f"./caged_project/STAGED/GROUPED/EXC/CAGEDEXC{year}.txt", separator=';', null_values=[""])
        for_df = pl.scan_csv(f"./caged_project/STAGED/GROUPED/FOR/CAGEDFOR{year}.txt", separator=';', null_values=[""])
        mov_df = self.format_salary(mov_df)
        exc_df = self.format_salary(exc_df)
        for_df = self.format_salary(for_df)
        
        combined_df = pl.concat([mov_df, for_df])
        exc_keys = ["competênciamov", "região", "uf", "município", "tipomovimentação", "salário"]
        movall = combined_df.join(exc_df.select(exc_keys), on=exc_keys, how="anti")
        movall = movall.collect()
        movall.write_csv(f"{self.curated_layer_base_dir}/MOVALL{year}.txt", separator=';')
        
    def create_movall(self):
        start = time()
        for year in ['2020', '2021', '2022', '2023', '2024']:
            self.create_year_movall(year)
            gc.collect()
        exec_time = time() - start
        print('CRIAÇÃO MOVALL')
        print(f"Tempo de execução: {exec_time/60:.2f} minutos")
 
if __name__ == "__main__":
    curatedLayer = CuratedLayer()
    curatedLayer.create_movall()
    