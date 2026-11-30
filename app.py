from flask import Flask

app = Flask(__name__)

"""
Rota inicial da API
"""
@app.get("/")
def inicio():
    return {
        "mensagem": "API funcionando"
    }

@app.post("/chamados")
def create_chamado():
    pass

@app.get("/chamados")
def get_chamados():
    pass
@app.get("/chamados/<int:chamado_id>")
def get_chamados_exemplo(chamado_id):
    return {
        "id": chamado_id,
        "titulo": "impressora com defeito",
        "status": "aberto",
        }