# qgrader

Sistema de evaluación automática (**Grader**) para ejercicios de computación cuántica.

## Instalación
```bash
pip install git+https://github.com/ui4054/graderAERtrainer.git
```

## Uso
```python
from qgrader import Grader, validar_grader

grader = Grader()
grader.check_punto1({"ejemplo": 123})
print(grader.grade())
```
