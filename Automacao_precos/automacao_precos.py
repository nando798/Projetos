import site
import requests 
from bs4 import BeautifulSoup
import time
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv
load_dotenv()


EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
URL_PRODUTO = os.getenv("URL_PRODUTO")
#Simula um navegador para nao ser bloqueado pelo site
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}
def verifica_preco(url, preco_desejado):
    try:
        site = BeautifulSoup(requests.get(url, headers=HEADERS).content, "html.parser")
        titulo = site.find("h1").get_text().strip()
    except:
        titulo = "Produto não identificado"
    preco_float = None

    if preco_float is not None and titulo is not None:
    # Abre o arquivo em modo 'append' (adicionar ao final)
        with open("historico_precos.txt", "a", encoding="utf-8") as arquivo:
            linha_log = f"{time.ctime()} - {titulo}: R${preco_float:.2f}\n"
            arquivo.write(linha_log)

        if preco_float <= preco_desejado:
            enviar_email(titulo, preco_float, url, EMAIL_USER, EMAIL_PASS)
    else:        
        print("⚠️ Pulando registro: Preço ou Título não capturados nesta rodada.")

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        print(f"Status Code: {response.status_code}")
        print("Conexão estabelecida com sucesso!")
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        print(f"Título da página capturado: {soup.title.string if soup.title else 'Nenhum'}")

    #IMPORTANTE: Você precisara inspecionar o site(F12) para achar a ID ou Classe do preço
    #Exemplo genérico: (muda de site para site)
        titulo_elem = soup.find("h1")
        preco_elem = soup.find("p", class_="price_color")
        
    
        if titulo_elem:
            try:        #Se ele existe pegamos o texto com segurança
                if preco_elem is not None:          
                    preco_texto = preco_elem.get_text()
            #2. tentamos d conversao matematica
                    preco_float = float(preco_texto.replace("£", "").replace("Â", "").strip())
            
                    if preco_float <= preco_desejado:
                        enviar_email(titulo, preco_float, url, EMAIL_USER, EMAIL_PASS)
                        return True
                    else:
                        print(f"O preço atual do {titulo} é R${preco_float:.2f}, ainda acima do desejado.")
                else:
                    print(f"⚠️ Não foi possível encontrar o elemento do título para: {titulo}")        
            except Exception as e:
                print(f"Erro ao processar o preço: {e}")
        else: print("⚠️ Erro: Título do produto nao encontrado no HTML.")
    
    except requests.RequestException as e:
        print(f"Erro ao acessar o site: {e}")
    return False
            
   
       #Limpeza da stringde preço para converter em flaot
         
def enviar_email(produto, valor, link, EMAIL_USER, EMAIL_PASS):
        
        msg = EmailMessage()
        msg["Subject"] = "Alerta de Preço!"
        msg["From"] = EMAIL_USER
        msg["To"] = EMAIL_USER # Enviado pra você mesmo
        conteudo_html = f"""
<html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #27ae60;">💰 O preço baixou!</h2>
        <p>O produto <strong>{produto}</strong> atingiu sua meta.</p>
        <p style="font-size: 18px;">Preço atual: <span style="color: #e67e22; font-weight: bold;">R${valor:.2f}</span></p>
        <a href="{link}" style="background-color: #2980b9; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Ver na Loja</a>
        <br><br>
        <small>Este é um alerta automático do seu Monitor de Preços.</small>
    </body>
</html>
"""

        msg.add_alternative(conteudo_html, subtype='html')
        
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL_USER, EMAIL_PASS)
            smtp.send_message(msg)
            print("📧 Email de alerta enviado com sucesso!")

    #Execução do script a casa 24 horas
url_produto = "Link_do_produto"
verifica_preco(URL_PRODUTO, 11500.00)

SEGUNDOS_24H = 60

if __name__ == "__main__":
    # 2. Verificamos se o link foi carregado corretamente do .env
    if not URL_PRODUTO:
        print("❌ Erro: URL_PRODUTO não encontrada no arquivo .env")
    else:
        # 3. Criamos o loop para rodar indefinidamente
        while True:
            try:
                print(f"\n--- {time.ctime()}: Iniciando verificação ---")
                sucesso = verifica_preco(URL_PRODUTO, 11500.00)
            
            except Exception as e:
                print(f"❌ Ocorreu um erro inesperado: {e}")
                print("🔄 Tentando novamente na próxima verificação...")
            
            print(f"⏳ Próxima verificação em 24 horas...")
            time.sleep(SEGUNDOS_24H)



