from ftplib import FTP, error_perm
from time import time
import os
import py7zr
import traceback

class RawLayer():
    
    def __init__(self):
        self.ftp_base_dir = 'pdet/microdados/NOVO CAGED'
        self.raw_layer_base_dir = './caged_project/RAW/'
        
        if not os.path.exists(self.raw_layer_base_dir): os.makedirs(self.raw_layer_base_dir)
    
    def downloadOneFile(self, ftp, remote_file, local_file, blocksize=8192):
        local_file_size = 0
        if os.path.exists(local_file):
            local_file_size = os.path.getsize(local_file)
        remote_file_size = ftp.size(remote_file)
        if local_file_size >= remote_file_size:
            return
        with open(local_file, 'ab') as f:
            def callback(data):
                f.write(data)
            ftp.retrbinary(f'RETR {remote_file}', callback, blocksize=blocksize, rest=local_file_size)
            
    
    def downloadFiles(self):
        download_to = os.path.join(self.raw_layer_base_dir, 'RAW_DATA')
        if os.path.exists(download_to):
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(download_to):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    total_size += os.path.getsize(fp)
            total_size_gb = total_size / (1024 ** 3)
            if total_size_gb >= 2.40:
                print(f"Already downloaded the RAW ziped data.")
                return
        if not os.path.exists(download_to): os.makedirs(download_to)
        start = time()
        ftp = FTP('ftp.mtps.gov.br', timeout=3600)
        ftp.encoding = 'latin1'
        ftp.login()
        ftp.cwd(self.ftp_base_dir)
        erros = 0
        total = 0
        for item in ftp.nlst():
            original_ftp_dir = ftp.pwd()
            if item in ['2020', '2021', '2022', '2023', '2024']:
                ftp.cwd(item)
                l_dir = ftp.pwd()
                for item_interno in ftp.nlst():
                    medium_dir = ftp.pwd()
                    ftp.cwd(item_interno)
                    for rar in ftp.nlst():
                        download_file_path =os.path.join(download_to, rar)
                        total += 1
                        try:
                            self.downloadOneFile(ftp, rar, download_file_path)
                        except error_perm:
                            traceback.print_exc()
                            erros += 1
                            print(f"Erro de permissão ao baixar arquivo: {rar}")
                        except Exception as e:
                            traceback.print_exc()
                            erros += 1
                            print(f"Erro ao baixar arquivo: {rar}")
                    ftp.cwd(l_dir)
                ftp.cwd(original_ftp_dir)
        ftp.quit()
        exec_time = time() - start
        print('DOWNLOAD DOS ARQUIVOS')
        print(f"Tempo de execução: {exec_time/60:.2f} minutos")
        print(f"Erros: {erros} | Total: {total}")
        print(f"Taxa de falha: {erros/total:.2f}")         
    
    def unzipFiles(self):
        extract_to = os.path.join(self.raw_layer_base_dir, 'RAW_DATA_UNZIPED')
        if not os.path.exists(extract_to): os.makedirs(extract_to)
        ziped_files_dir = os.path.join(self.raw_layer_base_dir, 'RAW_DATA')
        if os.path.exists(extract_to):
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(extract_to):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    total_size += os.path.getsize(fp)
            total_size_gb = total_size / (1024 ** 3)
            if total_size_gb >= 20.0:
                print(f"Already unziped data.")
                return
        start =  time()
        total = 0
        erros = 0
        for file in os.listdir(ziped_files_dir):
            try:
                total += 1
                with py7zr.SevenZipFile(os.path.join(ziped_files_dir, file), 'r') as zip_ref:
                    zip_ref.extractall(path=extract_to)
            except Exception as e:
                falhas += 1
                print(f"Erro ao extrair o arquivo: {file} | {e}")
        exec_time = time() - start
        print('EXTRAÇÃO DOS ARQUIVOS')
        print(f"Tempo de execução: {exec_time/60:.2f} minutos")
        print(f"Erros: {erros} | Total: {total}")
        print(f"Taxa de falha: {erros/total:.2f}")  
       
if __name__ == "__main__":
    rawLayer = RawLayer()
    rawLayer.downloadFiles()
    rawLayer.unzipFiles()