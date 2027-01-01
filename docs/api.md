# API reference

Everything here can be imported directly from `qla`. The functions are also in the subpackages `qla.block_encoding`, `qla.operations` and `qla.arithmetic`.

## Block encodings

```{eval-rst}
.. autoclass:: qla.BlockEncoding

.. autofunction:: qla.unitary

.. autofunction:: qla.banded_circulant
```

## Operations

```{eval-rst}
.. autofunction:: qla.lcu

.. autofunction:: qla.mat_mul

.. autofunction:: qla.tensor

.. autofunction:: qla.adjoint

.. autofunction:: qla.hadamard_test
```

## Arithmetic

```{eval-rst}
.. autofunction:: qla.adder_circ

.. autofunction:: qla.adder_mod_circ
```
