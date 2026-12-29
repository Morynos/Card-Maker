class_name BrewResult
extends RefCounted
## Wynik warzenia. Karta jest już w talii gracza.

var card: CardInstance
## Null, gdy kombinacja nie pasowała do żadnej receptury (Homunkulus).
var recipe: AlchemyRecipe
var is_new_discovery := false
