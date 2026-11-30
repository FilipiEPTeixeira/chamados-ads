from flask import Flask, request

app = Flask(__name__)

"""
Rota inicial da API
"""
@app.get("/")
def inicio():
    return {
        "mensagem": "API funcionando"
    }

@app.post("/chamado")
def create_chamado():
    global chamado
    global proximo_id

    chamado = request.get_json()

    chamado["id"] = proximo_id
    chamado.append(chamado)
    proximo_id += 1

    return{
        "messagem": "Chamado criado com sucesso",
        "chamado": chamado
    
    }, 200

@app.get("/chamado")
def get_chamado():
    global chamado
    return chamado

@app.get("/chamado/<int:chamado_id>")
def get_chamado_by_id(chamado_id):
    for chamado in chamado:
        if chamado["id"] == chamado_id:
            return chamado, 200
    return {"mensagem": "Chamado não encontrado"}, 404