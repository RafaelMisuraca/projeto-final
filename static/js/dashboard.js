document.addEventListener("DOMContentLoaded", async () => {
  console.log("[v0] Dashboard carregando...")
  const token = localStorage.getItem("token")

  // Verifica se o token existe
  if (!token) {
    console.log("[v0] Token não encontrado, redirecionando para login")
    window.location.href = "/login"
    return
  }

  console.log("[v0] Token encontrado:", token.substring(0, 20) + "...")

  const totalUsersSpan = document.getElementById("total-users")
  const totalResourcesSpan = document.getElementById("total-resources")

  try {
    console.log("[v0] Fazendo requisição para /api/dashboard")
    const response = await fetch("/api/dashboard", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })

    console.log("[v0] Status da resposta:", response.status)

    if (response.ok) {
      const data = await response.json()
      console.log("[v0] Dados recebidos:", data)
      totalUsersSpan.textContent = data.total_users
      totalResourcesSpan.textContent = data.total_resources
    } else if (response.status === 401) {
      console.log("[v0] Token inválido ou expirado")
      localStorage.removeItem("token")
      alert("Sessão expirada. Faça login novamente.")
      window.location.href = "/login"
    } else {
      const errorText = await response.text()
      console.error("[v0] Erro ao buscar dados:", response.status, errorText)
      alert(`Erro ao carregar dados do dashboard: ${response.status}`)
    }
  } catch (error) {
    console.error("[v0] Erro de conexão:", error)
    alert("Erro de conexão. Verifique sua internet.")
  }
})
