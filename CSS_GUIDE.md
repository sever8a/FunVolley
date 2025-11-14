# 📘 Guía de Clases CSS - FunVolley

## Sistema de Diseño Unificado

Este documento describe todas las clases CSS disponibles en FunVolley para mantener homogeneidad en todo el sitio.

---

## 📐 Variables CSS

Todas las variables se definen en `style.css` bajo `:root`:

### Colores
```css
--primary-color: #007bff;        /* Azul principal */
--secondary-color: #6c757d;       /* Gris secundario */
--success-color: #28a745;         /* Verde de éxito */
--warning-color: #ffc107;         /* Amarillo de alerta */
--danger-color: #dc3545;          /* Rojo de peligro */
--info-color: #17a2b8;            /* Cian de información */
--light-color: #f8f9fa;           /* Gris claro */
--dark-color: #343a40;            /* Gris oscuro */
--text-color: #333333;            /* Texto principal */
--text-muted: #6c757d;            /* Texto atenuado */
--border-color: #dee2e6;          /* Bordes */
--bg-light: #f8f9fa;              /* Fondo claro */
--bg-white: #ffffff;              /* Fondo blanco */
```

### Espaciado
```css
--spacing-xs: 0.25rem;    /* 4px */
--spacing-sm: 0.5rem;     /* 8px */
--spacing-md: 1rem;       /* 16px */
--spacing-lg: 1.5rem;     /* 24px */
--spacing-xl: 2rem;       /* 32px */
--spacing-2xl: 3rem;      /* 48px */
```

### Estilos
```css
--border-radius: 8px;
--border-radius-sm: 4px;
--border-radius-lg: 12px;
--box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
--box-shadow-md: 0 4px 16px rgba(0, 0, 0, 0.15);
--transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
```

---

## 🎨 Clases de Componentes

### Navegación
```html
<nav class="navbar">
    <div class="container">
        <a class="navbar-brand">Logo</a>
        <ul class="navbar-nav">
            <li><a class="nav-link">Enlace</a></li>
        </ul>
    </div>
</nav>
```

### Tarjetas
```html
<div class="card">
    <div class="card-header bg-primary">
        <h5>Título</h5>
    </div>
    <div class="card-body">
        <h6 class="card-title">Subtítulo</h6>
        <p class="card-text">Contenido</p>
    </div>
</div>
```

**Colores de header:** `bg-primary`, `bg-success`, `bg-warning`, `bg-danger`, `bg-info`

### Botones
```html
<!-- Variantes principales -->
<button class="btn btn-primary">Primario</button>
<button class="btn btn-secondary">Secundario</button>
<button class="btn btn-success">Éxito</button>
<button class="btn btn-warning">Alerta</button>
<button class="btn btn-danger">Peligro</button>
<button class="btn btn-info">Información</button>

<!-- Variantes outline -->
<button class="btn btn-outline-primary">Outline</button>

<!-- Tamaños -->
<button class="btn btn-sm">Pequeño</button>
<button class="btn btn-lg">Grande</button>

<!-- Estados -->
<button class="btn btn-primary" disabled>Deshabilitado</button>
<button class="btn btn-primary w-100">Ancho completo</button>
```

### Formularios
```html
<div class="form-group">
    <label class="form-label">Etiqueta</label>
    <input class="form-control" type="text" placeholder="Entrada">
</div>

<div class="form-group">
    <label class="form-label">Selección</label>
    <select class="form-select">
        <option>Opción 1</option>
    </select>
</div>

<textarea class="form-control"></textarea>
```

### Tablas
```html
<div class="table-responsive">
    <table class="table table-striped">
        <thead>
            <tr>
                <th>Encabezado</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>Celda</td>
            </tr>
        </tbody>
    </table>
</div>
```

### Badges
```html
<span class="badge bg-primary">Primario</span>
<span class="badge bg-success">Éxito</span>
<span class="badge bg-warning">Alerta</span>
<span class="badge bg-danger">Peligro</span>
```

---

## 📏 Layout y Grid

### Contenedor
```html
<div class="container">
    <!-- Ancho máximo: 1400px, centrado -->
</div>
```

### Filas y Columnas
```html
<div class="row">
    <div class="col-md-4">25%</div>
    <div class="col-md-6">50%</div>
    <div class="col-md-2">16.666%</div>
</div>
```

**Tamaños disponibles:**
- `col-md-2` (16.666%)
- `col-md-3` (25%)
- `col-md-4` (33.333%)
- `col-md-5` (41.666%)
- `col-md-6` (50%)
- `col-lg-*` (igual en desktop)

---

## 🔠 Tipografía

### Encabezados
```html
<h1>Encabezado 1 (2rem)</h1>
<h2>Encabezado 2 (1.5rem)</h2>
<h3>Encabezado 3 (1.25rem)</h3>
<h4>Encabezado 4 (1.25rem)</h4>
<h5>Encabezado 5 (1rem)</h5>
<h6>Encabezado 6 (0.875rem)</h6>
```

### Párrafos
```html
<p>Párrafo normal</p>
<p class="lead">Párrafo destacado (más grande)</p>
```

---

## 📦 Utilidades

### Espaciado
```html
<!-- Margen superior -->
<div class="mt-1">4px</div>
<div class="mt-2">16px</div>
<div class="mt-3">24px</div>
<div class="mt-4">32px</div>
<div class="mt-5">48px</div>

<!-- Margen inferior (mb-*) -->
<!-- Margen lateral (mx-auto) -->
```

### Display
```html
<div class="d-flex">Flexbox</div>
<div class="d-grid">Grid</div>
<div class="d-block">Bloque</div>
<div class="d-inline-block">Inline-block</div>
<div class="d-none">Oculto</div>
```

### Flexbox
```html
<div class="d-flex gap-2">
    <div>Elemento 1</div>
    <div>Elemento 2</div>
</div>

<!-- Alineación -->
<div class="d-flex justify-content-center">Centrado</div>
<div class="d-flex justify-content-between">Espacio entre</div>
<div class="d-flex align-items-center">Alineado verticalmente</div>
```

### Sombras
```html
<div class="shadow-sm">Sombra pequeña</div>
<div class="shadow">Sombra media</div>
<div class="shadow-md">Sombra mediana</div>
<div class="shadow-lg">Sombra grande</div>
```

### Texto
```html
<p class="text-center">Centrado</p>
<p class="text-muted">Atenuado</p>
<div class="border">Con borde</div>
<div class="border-rounded">Esquinas redondeadas</div>
```

---

## 🎯 Secciones Especiales

### Hero (Portada)
```html
<section class="hero">
    <h1>Título destacado</h1>
    <p class="lead">Subtítulo</p>
</section>
```

---

## 📱 Responsive Design

El CSS incluye puntos de quiebre automáticos:

- **Desktop**: 1024px+ (3 columnas)
- **Tablet**: 768px-1024px (2 columnas)
- **Móvil**: 480px-768px (1 columna, comprimido)
- **Móvil pequeño**: <480px (1 columna, muy comprimido)

Las clases se adaptan automáticamente.

---

## ♿ Accesibilidad

El sistema incluye soporte para:
- **Focus visible**: Navegación por teclado (`outline: 2px`)
- **Alto contraste**: `@media (prefers-contrast: more)`
- **Movimiento reducido**: `@media (prefers-reduced-motion: reduce)`
- **Modo oscuro**: `@media (prefers-color-scheme: dark)`

---

## 📋 Ejemplo Completo

```html
{% extends "base.html" %}

{% block content %}
<section class="hero mb-5">
    <h1>Bienvenido</h1>
    <p class="lead">Descripción</p>
</section>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-primary">
                <h5 class="mb-0">Tarjeta 1</h5>
            </div>
            <div class="card-body">
                <form>
                    <div class="form-group">
                        <label class="form-label">Campo</label>
                        <input class="form-control" type="text">
                    </div>
                    <button class="btn btn-success w-100">Enviar</button>
                </form>
            </div>
        </div>
    </div>

    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-info">
                <h5 class="mb-0">Tabla</h5>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-striped">
                        <thead>
                            <tr><th>Encabezado</th></tr>
                        </thead>
                        <tbody>
                            <tr><td>Dato</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}
```

---

## 🎨 Recomendaciones

1. **Usa variables CSS** en lugar de valores hardcoded
2. **Mantén consistencia** en colores (primario para acciones, éxito/peligro para confirmaciones)
3. **Utiliza badges** para información secundaria
4. **Aplica card-headers** a todos los bloques principales
5. **Respeta el espaciado** definido en variables
6. **Prueba en móvil** - el CSS es responsive automáticamente

---

## 📚 Archivos CSS

- `style.css` - Estilos globales y sistema de componentes
- `forms.css` - Estilos adicionales para formularios
- `modal.css` - Estilos para modales
- `marcador.css` - Estilos para el marcador
- `seguimiento.css` - Estilos para seguimiento de partidos

