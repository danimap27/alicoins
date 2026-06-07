# Cómo funcionan las AliExpress Coins

## Resumen

Las **AliExpress Coins** son un programa de fidelización: ganas monedas al
hacer compras, dejar reseñas o check-in diario, y luego las usas como
descuento en futuras compras (no se canjean por dinero).

## Mecánica

1. **Acumular**: compras, reseñas, check-in diario, juegos promocionales.
2. **Canjear**: 100 coins ≈ $1 USD de descuento. La tasa de cambio puede
   variar ligeramente según categoría.
3. **Apilable**: el descuento de coins se aplica ADEMÁS de cupones del
   vendedor y promociones.
4. **Por producto**: cada vendedor decide qué productos participan y cuánto
   descuento máximo aceptan (típicamente 5%-15% del precio).

## Cómo aparece en la web

En la página de producto, AliExpress muestra algo como:

> ⭐ Get €2.00 off with 100 coins
> "Available coins: 50. Collect 50 more to redeem."

El descuento se aplica automáticamente al hacer checkout si tienes suficientes
coins en tu cuenta.

## Lo que hacemos en Alicoins

Cuando pegas una URL de producto, Alicoins:

1. Extrae el producto vía API oficial (precio, imagen, título).
2. **Scrapea la página pública** del producto para extraer el `coinsCount`
   y `saveCoinAmount` del JSON embebido (`window.__INIT_DATA__`).
3. Te devuelve un `ProductInfo.coins` con:
   - `amount`: descuento exacto en €
   - `percent`: % de descuento
   - `coins_required`: cuántas coins necesitas

## Caveats

- El descuento de coins es por **producto individual**. Si el mismo producto
  es vendido por varios vendedores, cada uno puede ofrecer descuentos de
  coins distintos.
- Las coins son una **función de la cuenta del comprador**, no del producto
  en sí. Alicoins te dice "con cuántas coins aprovecharías este producto",
  no cuántas tienes.
- La API oficial de AliExpress Affiliate **NO** expone este dato. Por eso
  Alicoins hace scraping. El scraper puede fallar en páginas con
  autenticación, geofencing o renderizado JS muy agresivo (Fase 1); en
  Fase 2 añadiremos fallback con Playwright para esos casos.

## Recursos

- [AliExpress Coins help center](https://help.aliexpress.com/aliexpress/seller/knowledgeCenter?module=coinsPromo)
- [AliExpress Affiliate Portals](https://portals.aliexpress.com/)
