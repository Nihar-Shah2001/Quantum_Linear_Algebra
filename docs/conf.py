"""Sphinx configuration."""

from importlib.metadata import version as installed_version

project = "qla"
author = "Nihar Shah"
copyright = "2025, Nihar Shah"  # noqa: A001
version = release = installed_version("qlinalg")

extensions = [
    "matplotlib.sphinxext.plot_directive",
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.doctest",
    "sphinx.ext.intersphinx",
    "sphinx.ext.mathjax",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "sphinx_copybutton",
]
exclude_patterns = ["_build"]

# Report every reference that does not resolve. CI turns warnings into errors.
nitpicky = True
# NumPy documents NDArray under another name than the one autodoc finds.
nitpick_ignore = [("py:class", "numpy._typing._array.NDArray")]

intersphinx_mapping = {
    "numpy": ("https://numpy.org/doc/stable", None),
    "python": ("https://docs.python.org/3", None),
    "qiskit": ("https://quantum.cloud.ibm.com/docs/api/qiskit", None),
}

autodoc_member_order = "bysource"
autodoc_typehints = "description"
autodoc_typehints_description_target = "documented"
napoleon_numpy_docstring = False
napoleon_use_ivar = True

myst_enable_extensions = ["dollarmath"]
myst_heading_anchors = 3

plot_html_show_formats = False
plot_html_show_source_link = False
plot_include_source = True
plot_formats = [("svg", 100)]

copybutton_prompt_text = r">>> |\.\.\. |\$ "
copybutton_prompt_is_regexp = True

html_theme = "furo"
html_title = f"qla {release}"
html_theme_options = {
    "source_repository": "https://github.com/Nihar-Shah2001/Quantum_Linear_Algebra",
    "source_branch": "main",
    "source_directory": "docs/",
}
