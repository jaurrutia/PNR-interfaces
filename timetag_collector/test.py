from snAPI.Main import snAPI, MeasMode

sn = snAPI()
print("snAPI version / attrs matching rate:", [a for a in dir(sn) if "rate" in a.lower() or "count" in a.lower()])
print("has getCountRates:", hasattr(sn, "getCountRates"))
print("has timeTrace:", hasattr(sn, "timeTrace"))