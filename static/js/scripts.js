function logout() {
  const confirmar = confirm("Tem certeza que deseja sair?")
  if (confirmar) {
    console.log("[v0] Fazendo logout")
    localStorage.removeItem("token")
    window.location.href = "/login"
  }
}
