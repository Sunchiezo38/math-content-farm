RECIPES={}
def register(recipe_id):
    def deco(cls): RECIPES[recipe_id]=cls; return cls
    return deco
def get_recipe(recipe_id):
    if recipe_id not in RECIPES: raise KeyError(f"unknown recipe: {recipe_id}")
    return RECIPES[recipe_id]
