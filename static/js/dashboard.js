document.addEventListener("DOMContentLoaded", () => {

    const sidebar = document.getElementById("sidebar");
    const toggleMenu = document.getElementById("toggle-menu");
    const grupos = document.querySelectorAll(".grupo-menu");

    const rutas = {
        "Inicio": "/",
        "Categorías": "/modulo/categoria/",
        "Productos": "/modulo/producto/",
        "Administradores": "/modulo/administrador/",
        "Cajeros": "/modulo/cajero/",
        "Meseros": "/modulo/mesero/",
        "Cocina": "/modulo/cocina/",
        "Domiciliarios": "/modulo/domiciliario/",
        "Clientes": "/modulo/cliente/",
        "Mesas": "/modulo/mesa/",
        "Reservas": "/modulo/reserva/",
        "Inventario": "/modulo/inventario/",
        "Movimientos": "/modulo/movimiento_inventario/",
        "Compras": "/modulo/compra/",
        "Detalles de compra": "/modulo/detalle_compra/",
        "Pedidos": "/modulo/pedido/",
        "Detalles de pedido": "/modulo/detalle_pedido/",
        "Historial de estados": "/modulo/historial_estado/",
        "Domicilios": "/modulo/domicilio/",
        "Pagos": "/modulo/pago/",
        "Recibos": "/modulo/recibo/"
    };

    function cambiarMenu(cerrado) {
        if (!sidebar || !toggleMenu) return;

        sidebar.classList.toggle("cerrado", cerrado);
        sidebar.inert = cerrado;

        toggleMenu.setAttribute(
            "aria-expanded", String(!cerrado)
        );
    }

    if (window.innerWidth <= 768) {
        cambiarMenu(true);
    }

    if (toggleMenu && sidebar) {
        toggleMenu.addEventListener("click", () => {
            cambiarMenu(!sidebar.classList.contains("cerrado"));
        });
    }

    grupos.forEach(grupo => {
        grupo.addEventListener("toggle", () => {
            if (grupo.open) {
                grupos.forEach(otro => {
                    if (otro !== grupo) otro.open = false;
                });
            }
        });
    });

    function seleccionar(modulo) {
        document.querySelectorAll(".opcion-menu")
            .forEach(opcion => {

                const activo = opcion.dataset.modulo === modulo;

                opcion.classList.toggle("activo", activo);

                if (activo) {
                    const grupo = opcion.closest("details");
                    if (grupo) grupo.open = true;
                }
            });
    }

    const pendiente = new URLSearchParams(
        window.location.search
    ).get("pendiente");

    function mostrarPendiente(modulo) {

        const inicio = document.getElementById("vista-inicio");
        const vista = document.getElementById("vista-modulo");

        if (!inicio || !vista) return;

        inicio.hidden = true;
        vista.hidden = false;

        document.getElementById("titulo-modulo").textContent = modulo;
        document.getElementById("ruta-modulo").textContent = modulo;

        seleccionar(modulo);
    }

    const actual = Object.keys(rutas).find(
        nombre => rutas[nombre] === window.location.pathname
    );

    if (actual) seleccionar(actual);

    if (pendiente) mostrarPendiente(pendiente);

    document.querySelectorAll("[data-modulo]")
        .forEach(boton => {

            boton.addEventListener("click", () => {

                const modulo = boton.dataset.modulo;

                if (rutas[modulo]) {
                    window.location.href = rutas[modulo];
                    return;
                }

                window.location.href =
                    "/?pendiente=" + encodeURIComponent(modulo);
            });
        });
});