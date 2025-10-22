document.addEventListener("DOMContentLoaded", () => {
  const token = localStorage.getItem("token")

  if (!token) {
    console.log("Token não encontrado, redirecionando para login")
    window.location.href = "/login"
    return
  }

  const tbody = document.querySelector("#usuariosTable tbody")

  async function fetchUsuarios() {
    try {
      const response = await fetch("/api/usuarios", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (response.status === 401) {
        console.log("Token inválido, redirecionando para login")
        localStorage.removeItem("token")
        alert("Sessão expirada. Faça login novamente.")
        window.location.href = "/login"
        return []
      }

      const usuarios = await response.json()
      return usuarios
    } catch (error) {
      console.error("Erro ao buscar usuários:", error)
      return []
    }
  }

  async function renderUsuarios() {
    const usuarios = await fetchUsuarios()
    tbody.innerHTML = ""
    usuarios.forEach((usuario) => {
      const tr = document.createElement("tr")
      tr.innerHTML = `
                <td>${usuario.id}</td>
                <td>${usuario.nome}</td>
                <td>${usuario.papel}</td>
                <td>
                    <button onclick="editarUsuario(${usuario.id})">Editar</button>
                    <button onclick="deletarUsuario(${usuario.id})">Deletar</button>
                </td>
            `
      tbody.appendChild(tr)
    })
  }

  window.deletarUsuario = (id) => {
    if (!confirm("Tem certeza que deseja deletar este usuário?")) {
      return
    }

    fetch(`/api/usuarios/${id}`, {
      method: "DELETE",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    }).then((response) => {
      if (response.ok) {
        renderUsuarios()
      } else if (response.status === 401) {
        localStorage.removeItem("token")
        alert("Sessão expirada. Faça login novamente.")
        window.location.href = "/login"
      } else {
        console.error("Erro ao deletar usuário")
      }
    })
  }

  window.editarUsuario = (id) => {
    fetch(`/api/usuarios/${id}`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then((response) => {
        if (response.status === 401) {
          localStorage.removeItem("token")
          alert("Sessão expirada. Faça login novamente.")
          window.location.href = "/login"
          return
        }
        return response.json()
      })
      .then((usuario) => {
        if (!usuario) return

        const novoNome = prompt("Novo nome:", usuario.nome)
        const novoPapel = prompt("Novo papel:", usuario.papel)

        if (!novoNome || !novoPapel) return

        fetch(`/api/usuarios/${id}`, {
          method: "PUT",
          headers: {
            Authorization: `Bearer ${token}`,
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            nome: novoNome,
            papel: novoPapel,
          }),
        }).then((response) => {
          if (response.ok) {
            renderUsuarios()
          } else {
            console.error("[v0] Erro ao editar usuário")
          }
        })
      })
  }

  renderUsuarios()
})
