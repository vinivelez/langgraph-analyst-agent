\# Agente Analista Autónomo: Orquestación de IA (C-Level Operations)



Este proyecto es una implementación de arquitectura de agentes autónomos diseñada para automatizar el análisis estratégico. Combina capacidades de razonamiento dinámico, acceso a conocimiento privado corporativo y búsqueda en tiempo real.



\## 🧠 Arquitectura del Sistema

El agente fue construido siguiendo el paradigma de \*\*Máquina de Estados\*\* (LangGraph), permitiendo un flujo de trabajo resiliente y escalable:



\*   \*\*Cerebro:\*\* Claude 3.5 Haiku ( Anthropic API).

\*   \*\*Orquestación:\*\* LangGraph para la gestión de nodos y ruteo condicional de tareas.

\*   \*\*Memoria (RAG):\*\* Gestión de documentos internos mediante `FAISS` (base de datos vectorial) y `RecursiveCharacterTextSplitter`.

\*   \*\*Herramientas:\*\* Integración de búsqueda web en tiempo real (DuckDuckGo) y cálculo matemático autónomo para proyecciones financieras.

\*   \*\*Interfaz:\*\* Streamlit (UI interactiva para visualización del razonamiento).



\## 🚀 Valor Estratégico

Este agente resuelve la ineficiencia operativa de consultar múltiples fuentes de datos manualmente. 

1\. \*\*Reducción de Tiempo:\*\* Analiza documentos complejos (PDFs) en segundos.

2\. \*\*Razonamiento Multimodal:\*\* Combina datos estáticos (PDFs internos) con datos dinámicos (internet).

3\. \*\*Escalabilidad:\*\* Gracias al uso de grafos, es posible inyectar nuevos nodos de control humano (\*Human-in-the-Loop\*) sin refactorizar el código base.



\## 🛠️ Stack Tecnológico

\*   \*\*Lenguaje:\*\* Python 3.14

\*   \*\*Frameworks:\*\* LangChain, LangGraph, Streamlit.

\*   \*\*Embeddings:\*\* `all-MiniLM-L6-v2` (Local, sin dependencia de APIs externas para vectorización).



\## 📋 Instrucciones de Ejecución

1\. Clonar el repositorio.

2\. Configurar variables de entorno en archivo `.env` (`ANTHROPIC\_API\_KEY`).

3\. Instalar dependencias: `pip install -r requirements.txt`

4\. Ejecutar: `streamlit run app\_ui.py`



\---

\*Desarrollado como proyecto de especialización en Arquitectura de Agentes de IA.\*

