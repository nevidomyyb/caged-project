from ftplib import FTP, error_perm
from time import time
import os
import py7zr
import traceback
import glob
import polars as pl

class StagedLayer():
    
    def __init__(self):
        pl.Config.set_streaming_chunk_size(100)
        self.staged_layer_base_dir = './caged_project/STAGED/'
        self.ziped_dir = './caged_project/RAW/RAW_DATA_UNZIPED/'
        
        if not os.path.exists(self.staged_layer_base_dir): os.makedirs(self.staged_layer_base_dir)
        self.columns = [
            "competênciamov", "região", "uf", "município", "saldomovimentação", "graudeinstrução",
            "idade", "raçacor", "sexo", "tipomovimentação", "tipodeficiência", "salário", "competênciadec",
            "competênciaexc", "indicadordeexclusão", "indicadorforadoprazo"        
        ]
        self.types_memory = {
            "EXC": 0.024,
            "FOR": 0.37,
            "MOV": 9.5
        }
    def group(self):
        start = time()
        erros = 0
        total = 0
        
        for year in ['2020', '2021', '2022', '2023', '2024']:
            for type_ in ['EXC', 'MOV', 'FOR']:
                erros_, total_ = self.group_single(year, type_)
                erros+= erros_
                total+= total_
        
        exec_time = time() - start
        if erros+total > 0:
            print('AGRUPAMENTO DOS ARQUIVOS')
            print(f"Tempo de execução: {exec_time/60:.2f} minutos")
            print(f"Erros: {erros} | Total: {total}")
            print(f"Taxa de falha: {erros/total:.2f}")  
    
    def group_single(self, year: int, type_: str):
        save_to = os.path.join(self.staged_layer_base_dir, "GROUPED",type_)
        if not os.path.exists(save_to): os.makedirs(save_to)
        if os.path.exists(save_to):
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(save_to):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    total_size += os.path.getsize(fp)
            total_size_gb = total_size / (1024 ** 3)
            if total_size_gb >= self.types_memory[type_]:
                print(f"Already grouped {type_} data.")
                return 0, 0
        lazy_frames = []
        files = glob.glob(f"{self.ziped_dir}CAGED{type_}{year}*.txt")
        erros = 0
        total = 0
        for file in files:
            try:
                total += 1
                if os.path.getsize(file) > 0:
                    lazy_frame = (pl.scan_csv(file, separator=';', has_header=True))
                    for column in self.columns:
                        if column not in lazy_frame.collect_schema().names():
                            lazy_frame = lazy_frame.with_columns(pl.lit(None).alias(column))
                    for column in lazy_frame.collect_schema().names():
                        if column not in self.columns:
                            lazy_frame = lazy_frame.drop(column)
                    lazy_frames.append(lazy_frame)
            except Exception as e:
                erros += 1
                print(f"Arquivo {file} falhou | Erro: {e}")
        if len(lazy_frames) > 0:
            expected_schema = lazy_frames[0].collect_schema()
            lazy_frames = [
                df.with_columns([pl.col(col).cast(expected_schema[col]) for col in df.collect_schema().names()])
                for df in lazy_frames
            ]
            combined_df: pl.DataFrame = pl.concat(lazy_frames)
            final_df = combined_df.collect()
            final_df.write_csv(f"{save_to}/CAGED{type_}{year}.txt", separator=";")
        return erros, total
   
if __name__ == "__main__":
    stagedLayer = StagedLayer()
    stagedLayer.group()
    