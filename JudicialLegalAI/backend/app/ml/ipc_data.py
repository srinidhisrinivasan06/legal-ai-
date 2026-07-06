"""
IPC Section database with keywords for rule-based matching.
"""

IPC_SECTIONS = {
    "IPC 302": {
        "title": "Murder",
        "keywords": ["murder", "killed", "death", "homicide", "deceased", "shot dead", "stabbed to death", "killed intentionally"],
        "description": "Punishment for murder - death or imprisonment for life"
    },
    "IPC 304": {
        "title": "Culpable Homicide Not Amounting to Murder",
        "keywords": ["culpable homicide", "not amounting to murder", "rash act causing death", "negligent death"],
        "description": "Culpable homicide not amounting to murder"
    },
    "IPC 307": {
        "title": "Attempt to Murder",
        "keywords": ["attempt to murder", "tried to kill", "attempted killing", "shot at", "attacked with intent to kill"],
        "description": "Attempt to commit murder"
    },
    "IPC 376": {
        "title": "Rape",
        "keywords": ["rape", "sexual assault", "sexual violence", "ravished", "sexual intercourse without consent"],
        "description": "Punishment for rape"
    },
    "IPC 379": {
        "title": "Theft",
        "keywords": ["theft", "stole", "stolen", "taking property", "without consent", "pickpocket", "shoplifting", "took away"],
        "description": "Punishment for theft"
    },
    "IPC 380": {
        "title": "Theft in Dwelling House",
        "keywords": ["theft in house", "house theft", "burglary", "broke into house", "entered dwelling", "stole from home"],
        "description": "Theft in dwelling house, etc."
    },
    "IPC 392": {
        "title": "Robbery",
        "keywords": ["robbery", "robbed", "snatched", "dacoity", "forceful taking", "looted"],
        "description": "Punishment for robbery"
    },
    "IPC 395": {
        "title": "Dacoity",
        "keywords": ["dacoity", "gang robbery", "armed robbery", "five or more persons", "looted collectively"],
        "description": "Punishment for dacoity"
    },
    "IPC 406": {
        "title": "Criminal Breach of Trust",
        "keywords": ["breach of trust", "misappropriation", "entrusted property", "dishonest misuse", "fiduciary"],
        "description": "Punishment for criminal breach of trust"
    },
    "IPC 420": {
        "title": "Cheating",
        "keywords": ["cheating", "fraud", "deceived", "misrepresentation", "fraudulent", "false promise", "duped", "swindled"],
        "description": "Cheating and dishonestly inducing delivery of property"
    },
    "IPC 498A": {
        "title": "Cruelty by Husband or Relatives",
        "keywords": ["cruelty", "dowry", "harassment by husband", "domestic violence", "matrimonial cruelty", "dowry demand"],
        "description": "Husband or relative of husband of a woman subjecting her to cruelty"
    },
    "IPC 354": {
        "title": "Assault on Woman with Intent to Outrage Modesty",
        "keywords": ["modesty", "outrage modesty", "assault on woman", "molested", "indecent assault", "touched inappropriately"],
        "description": "Assault or criminal force to woman with intent to outrage her modesty"
    },
    "IPC 326": {
        "title": "Voluntarily Causing Grievous Hurt by Dangerous Weapons",
        "keywords": ["grievous hurt", "dangerous weapon", "acid attack", "serious injury", "maimed", "knife attack"],
        "description": "Voluntarily causing grievous hurt by dangerous weapons or means"
    },
    "IPC 323": {
        "title": "Voluntarily Causing Hurt",
        "keywords": ["assault", "hurt", "beaten", "attacked", "physical fight", "punched", "kicked", "bodily harm"],
        "description": "Punishment for voluntarily causing hurt"
    },
    "IPC 341": {
        "title": "Wrongful Restraint",
        "keywords": ["wrongful restraint", "blocked", "prevented from moving", "confined", "restrained"],
        "description": "Punishment for wrongful restraint"
    },
    "IPC 363": {
        "title": "Kidnapping",
        "keywords": ["kidnapping", "kidnapped", "abduction", "taken away", "missing child", "taken without consent"],
        "description": "Punishment for kidnapping"
    },
    "IPC 366": {
        "title": "Kidnapping/Abduction of Woman",
        "keywords": ["abducted woman", "kidnapped girl", "forced marriage", "trafficking", "compelled woman"],
        "description": "Kidnapping, abducting or inducing woman to compel her marriage"
    },
    "IPC 384": {
        "title": "Extortion",
        "keywords": ["extortion", "blackmail", "threatened", "demand money", "coercion for money"],
        "description": "Punishment for extortion"
    },
    "IPC 465": {
        "title": "Forgery",
        "keywords": ["forgery", "forged document", "fake document", "fabricated", "counterfeit", "falsified"],
        "description": "Punishment for forgery"
    },
    "IPC 468": {
        "title": "Forgery for Purpose of Cheating",
        "keywords": ["forged for cheating", "false document for fraud", "fabricated to deceive"],
        "description": "Forgery for purpose of cheating"
    },
    "IPC 471": {
        "title": "Using Forged Document as Genuine",
        "keywords": ["used forged document", "presented fake document", "forged certificate used"],
        "description": "Using as genuine a forged document"
    },
    "IPC 489A": {
        "title": "Counterfeiting Currency Notes",
        "keywords": ["counterfeit currency", "fake notes", "forged currency", "fake money"],
        "description": "Counterfeiting currency notes or bank notes"
    },
    "IPC 153A": {
        "title": "Promoting Enmity Between Groups",
        "keywords": ["communal tension", "religious hatred", "inciting violence", "promoting enmity", "hate speech"],
        "description": "Promoting enmity between different groups on grounds of religion, race, etc."
    },
    "IPC 186": {
        "title": "Obstructing Public Servant",
        "keywords": ["obstructed police", "resisted arrest", "hindered officer", "blocked officer"],
        "description": "Obstructing public servant in discharge of public functions"
    },
    "IPC 201": {
        "title": "Causing Disappearance of Evidence",
        "keywords": ["destroyed evidence", "concealed body", "tampered evidence", "hid evidence"],
        "description": "Causing disappearance of evidence of offence"
    },
    "IPC 34": {
        "title": "Common Intention",
        "keywords": ["common intention", "conspiracy", "acted together", "joint act", "in furtherance of"],
        "description": "Acts done by several persons in furtherance of common intention"
    },
    "IPC 120B": {
        "title": "Criminal Conspiracy",
        "keywords": ["criminal conspiracy", "conspired", "planned together", "hatched a plan", "colluded"],
        "description": "Punishment of criminal conspiracy"
    },
    "IPC 504": {
        "title": "Intentional Insult",
        "keywords": ["intentional insult", "provoked", "abused verbally", "insulted to provoke"],
        "description": "Intentional insult with intent to provoke breach of the peace"
    },
    "IPC 506": {
        "title": "Criminal Intimidation",
        "keywords": ["threatened", "intimidated", "death threat", "threat to harm", "menaced"],
        "description": "Punishment for criminal intimidation"
    },
    "IPC 420": {
        "title": "Cheating",
        "keywords": ["cheated", "defrauded", "misled", "false representation", "induced to deliver property"],
        "description": "Cheating and dishonestly inducing delivery of property"
    },
}
