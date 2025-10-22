document.addEventListener("DOMContentLoaded", () => {
  const token = localStorage.getItem("token")

  if (!token) {
    window.location.href = "/login"
    return
  }

  const formContainer = document.getElementById("form_container")
  const recursoForm = document.getElementById("recurso_form")
  const btnNovoRecurso = document.getElementById("btn_novo_recurso")
  const btnCancelar = document.getElementById("btn_cancelar")
  const mensagem = document.getElementById("mensagem")
  const formTitle = document.getElementById("form_title")

  let editandoId = null

  // Carregar recursos
  carregarRecursos()

  // Botão novo recurso
  btnNovoRecurso.addEventListener("click", () => {
    editandoId = null
    formTitle.textContent = "Novo Recurso"
    recursoForm.reset()
    formContainer.style.display = "block"
    mensagem.textContent = ""
  })

  // Botão cancelar
  btnCancelar.addEventListener("click", () => {
    formContainer.style.display = "none"
    recursoForm.reset()
    editandoId = null
  })

  // Submit do formulário
  recursoForm.addEventListener("submit", async (e) => {
    e.preventDefault()

    const dados = {
      nome: document.getElementById("nome").value.trim(),
      tipo: document.getElementById("tipo").value.trim(),
      quantidade: Number.parseInt(document.getElementById("quantidade").value),
      status: document.getElementById("status").value,
    }

    if (!dados.nome || !dados.tipo || !dados.status) {
      mensagem.textContent = "Preencha todos os campos"
      mensagem.style.color = "red"
      return
    }

    try {
      const url = editandoId ? `/api/recursos/${editandoId}` : "/api/recursos"
      const method = editandoId ? "PUT" : "POST"

      const response = await fetch(url, {
        method: method,
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(dados),
      })

      const data = await response.json()

      if (response.ok) {
        mensagem.textContent = editandoId ? "Recurso atualizado com sucesso!" : "Recurso criado com sucesso!"
        mensagem.style.color = "green"
        formContainer.style.display = "none"
        recursoForm.reset()
        editandoId = null
        carregarRecursos()
      } else {
        mensagem.textContent = data.mensagem || "Erro ao salvar recurso"
        mensagem.style.color = "red"
      }
    } catch (err) {
      console.error("Erro:", err)
      mensagem.textContent = "Erro de conexão"
      mensagem.style.color = "red"
    }
  })

  // Função para carregar recursos
  async function carregarRecursos() {
    try {
      const response = await fetch("/api/recursos", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (response.status === 401) {
        localStorage.removeItem("token")
        window.location.href = "/login"
        return
      }

      const data = await response.json()
      const tbody = document.getElementById("recursos_tbody")

      if (data.dados && data.dados.length > 0) {
        tbody.innerHTML = data.dados
          .map(
            (recurso) => `
                    <tr>
                        <td>${recurso.id}</td>
                        <td>${recurso.nome}</td>
                        <td>${recurso.tipo}</td>
                        <td>${recurso.quantidade}</td>
                        <td>${recurso.status}</td>
                        <td>
                            <button onclick="editarRecurso(${recurso.id})" class="btn-edit">Editar</button>
                            <button onclick="deletarRecurso(${recurso.id})" class="btn-delete">Deletar</button>
                        </td>
                    </tr>
                `,
          )
          .join("")
      } else {
        tbody.innerHTML = '<tr><td colspan="6">Nenhum recurso encontrado</td></tr>'
      }
    } catch (err) {
      console.error("Erro ao carregar recursos:", err)
      document.getElementById("recursos_tbody").innerHTML = '<tr><td colspan="6">Erro ao carregar recursos</td></tr>'
    }
  }

  // Função para editar recurso
  window.editarRecurso = async (id) => {
    try {
      const response = await fetch(`/api/recursos/${id}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const recurso = await response.json()
        editandoId = id
        formTitle.textContent = "Editar Recurso"
        document.getElementById("nome").value = recurso.nome
        document.getElementById("tipo").value = recurso.tipo
        document.getElementById("quantidade").value = recurso.quantidade
        document.getElementById("status").value = recurso.status
        formContainer.style.display = "block"
        mensagem.textContent = ""
      }
    } catch (err) {
      console.error("Erro ao buscar recurso:", err)
      mensagem.textContent = "Erro ao carregar recurso"
      mensagem.style.color = "red"
    }
  }

  // Função para deletar recurso
  window.deletarRecurso = async (id) => {
    if (!confirm("Tem certeza que deseja deletar este recurso?")) {
      return
    }

    try {
      const response = await fetch(`/api/recursos/${id}`, {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      const data = await response.json()

      if (response.ok) {
        mensagem.textContent = "Recurso deletado com sucesso!"
        mensagem.style.color = "green"
        carregarRecursos()
      } else {
        mensagem.textContent = data.mensagem || "Erro ao deletar recurso"
        mensagem.style.color = "red"
      }
    } catch (err) {
      console.error("Erro ao deletar recurso:", err)
      mensagem.textContent = "Erro de conexão"
      mensagem.style.color = "red"
    }
  }
})
