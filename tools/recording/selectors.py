"""Single place for UI selectors, so a UI change means fixing this file only."""

LOGIN_USER = "input[name=username]"
LOGIN_PASSWORD = "input[name=password]"
LOGIN_SUBMIT = "[type=submit]"

MODAL = ".escr-modal"
AUTOCOMPLETE_OPTION = ".escr-autocomplete-option"
IMAGE_CARD = ".escr-image-card"
CARD_MENU_BUTTON = ".context-menu-button"
IMAGE_CHECKBOX = ".image-checkbox"
MULTI_TRIGGER = ".escr-multiselect-trigger"
MULTI_ACTION = ".escr-multiselect-action-btn"
MULTI_OPTION = ".escr-multiselect-option"

# editor (segmentation panel toolbar)
VIEW_LINES = "label[for=segmentation-view-mode-lines]"
VIEW_MASKS = "label[for=segmentation-view-mode-masks]"
VIEW_REGIONS = "label[for=segmentation-view-mode-regions]"
LINE_NUMBERS = "#line-numbers-toggle label"
AUTO_ORDER = "#toggle-auto-order label"
ADD_LINES = "#add-lines label"
ADD_REGIONS = "#add-regions label"
