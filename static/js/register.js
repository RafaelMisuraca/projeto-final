document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("register_form")
  const mensagem = document.getElementById("mensagem")
  const btnSubmit = document.getElementById("btn_submit")

  if (!form) {
    console.error("Formulário de registro não encontrado")
    return
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault()

    const nome = document.getElementById("nome").value.trim()
    const senha = document.getElementById("senha").value.trim()
    const papel = document.getElementById("papel").value

    if (!nome || !senha || !papel) {
      mensagem.textContent = "Por favor, preencha todos os campos"
      mensagem.style.color = "red"
      return
    }

    btnSubmit.disabled = true
    btnSubmit.textContent = "Registrando..."
    mensagem.textContent = ""

    try {
      const response = await fetch("/api/register", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ nome, senha, papel }),
      })

      const data = await response.json()

      if (response.ok) {
        mensagem.textContent = data.mensagem || "Usuário registrado com sucesso!"
        mensagem.style.color = "green"

        setTimeout(() => {
          window.location.href = "/login"
        }, 1500)
      } else {
        mensagem.textContent = data.mensagem || "Erro ao registrar usuário"
        mensagem.style.color = "red"
        btnSubmit.disabled = false
        btnSubmit.textContent = "Registrar"
      }
    } catch (err) {
      console.error("Erro ao registrar:", err)
      mensagem.textContent = "Erro de conexão. Tente novamente."
      mensagem.style.color = "red"
      btnSubmit.disabled = false
      btnSubmit.textContent = "Registrar"
    }
  })
})
