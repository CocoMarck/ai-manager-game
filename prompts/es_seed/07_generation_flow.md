## Flujo de generación

### Orden de desarrollo
1. Validar dependencias para entorno de desarrollo
    
    Lee [requirements.txt](../requirements.txt). 
    
    Si no exista alguna, decirle al usuario/dev que las instale.

2. Code: Base funcional

    1. Hacer dependencias python nativas 
    2. Hacer dependencias no `pygame`.
    3. Hacer dependencias entities `pygame`.
    4. Debug: Validación de dependencias funcionales.
    5. Hacer entidades de juego.
    6. Debug: Validación de dependencias funcionales.
    7. Debug: Probar todo. Si jala, seguir con los siguientes pasos.

3. Recursos: Lo visual/sonoro
    
    1. Hacer iconos -> Debug.
    2. Hacer background -> Debug.
    3. Hacer imágenes de entidades -> Debug.
    4. Hacer SFX -> Debug.
    5. Hacer música -> Debug.

4. Uso de recursos: Implementación final
    
    > Debug significa validar que funcione.
    1. Usar icono -> Debug.
    2. Usar background -> Debug.
    3. Usar imágenes de entidades -> Debug.
    4. Usar SFX -> Debug.
    5. Usar música -> Debug.
    6. Debug: Validar que todo funcione.

5. Abrir el juego de forma asíncrona.