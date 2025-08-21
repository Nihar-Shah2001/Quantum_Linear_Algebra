from qla.block_encoding.block_encoding import BlockEncoding

def _validate_inputs(A: BlockEncoding, B: BlockEncoding):
    """Ensure both are BlockEncoding objects."""

    # Type check
    if not isinstance(A, BlockEncoding) or (B,BlockEncoding):
            raise TypeError(
                f"One of the elements is not a BlockEncoding ""
            )