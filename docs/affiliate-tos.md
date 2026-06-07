# Alicoins Affiliate — TOS y cumplimiento

## Estado del programa

Alicoins participa en el **AliExpress Affiliate Program** (Admitad / Portals).
La comisión típica es **3-9% del precio del producto**, según categoría, con
cookie de atribución de **30 días**.

## Lo que sí podemos hacer

✅ Convertir URLs de AliExpress a URLs con nuestro `tracking_id`
✅ Mostrar precios actuales de productos (vía API oficial)
✅ Mostrar el descuento de AliExpress Coins (vía scraping de la página pública)
✅ Buscar el mismo producto en otros vendedores
✅ Tracking interno de clicks para estimar conversiones

## Lo que NO debemos hacer (por TOS)

❌ Inducir al usuario a comprar (no somos tienda, somos herramienta de comparación)
❌ Mostrar precios falsos o desactualizados
❌ Esconder el hecho de que usamos links de afiliado (es obligatorio declararlo)
❌ Hacer scraping masivo de AliExpress (sólo de páginas públicas con throttling)
❌ Usar los datos de la API para competir directamente con AliExpress

## Disclosure obligatorio

En la web/app, en una zona visible (footer o popup), debe aparecer:

> "Los enlaces de Alicoins son enlaces de afiliado. Si compras a través de
> ellos, recibimos una pequeña comisión sin coste adicional para ti."

(En inglés, si el target es internacional: "Affiliate links. We may earn a
commission on purchases made through these links.")

## RGPD

- Los clicks se logean con `ip_hash = SHA-256(ip + salt)`, no la IP en claro.
- El `user_agent` se trunca a 500 chars.
- Hay que mantener una [Política de Privacidad](https://alicoins.es/privacy)
  accesible desde el footer.

## Disclaimer

> Alicoins es una herramienta independiente. No estamos afiliados a, mantenido
> por, o respaldado por AliExpress.com. Todas las marcas pertenecen a sus
> respectivos dueños.
