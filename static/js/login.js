document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("login_form")
  const mensagem = document.getElementById("mensagem")
  const nomeInput = document.getElementById("nome")
  const senhaInput = document.getElementById("senha")
  const btnSubmit = form.querySelector('button[type="submit"]')

  if (!form) {
    console.error("Formulário de login não encontrado")
    return
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault()

    // Coleta e valida os dados
    const nome = nomeInput.value.trim()
    const senha = senhaInput.value.trim()

    // Validação adicional
    if (!nome || !senha) {
      mensagem.textContent = "Por favor, preencha todos os campos"
      mensagem.style.color = "red"
      return
    }

    // Desabilita o botão durante o carregamento
    btnSubmit.disabled = true
    btnSubmit.textContent = "Entrando..."
    mensagem.textContent = ""

    try {
      const response = await fetch("/api/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ nome, senha }),
      })

      const data = await response.json()

      if (response.ok) {
        mensagem.textContent = data.mensagem || "Login realizado com sucesso!"
        mensagem.style.color = "green"

        // Salva o token
        localStorage.setItem("token", data.token)

        // Redireciona após um pequeno delay
        setTimeout(() => {
          window.location.href = "/dashboard"
        }, 500)
      } else {
        mensagem.textContent = data.mensagem || "Erro ao fazer login"
        mensagem.style.color = "red"
        btnSubmit.disabled = false
        btnSubmit.textContent = "Entrar"
      }
    } catch (err) {
      console.error("Erro ao fazer login:", err)
      mensagem.textContent = "Erro de conexão. Tente novamente."
      mensagem.style.color = "red"
      btnSubmit.disabled = false
      btnSubmit.textContent = "Entrar"
    }
  })
})
