const workspaceSidebar = document.querySelector(".sidebar");
const compactWorkspace = window.matchMedia("(max-width: 760px)");

function syncWorkspaceNavigation() {
    workspaceSidebar.open = !compactWorkspace.matches;
}

syncWorkspaceNavigation();
compactWorkspace.addEventListener("change", syncWorkspaceNavigation);
