import joblib

files = [
    "artifacts/content_based_model.joblib",
    "artifacts/collaborative_model.joblib"
]

for file in files:
    print("\n" + "=" * 65)
    print("FILE:", file)
    print("=" * 65)

    model = joblib.load(file)

    print("Kiểu dữ liệu:", type(model))

    if isinstance(model, dict):
        print("Các thành phần:")
        for key, value in model.items():
            print("\n- Tên:", key)
            print("  Kiểu:", type(value))

            if hasattr(value, "shape"):
                print("  Kích thước:", value.shape)
            elif hasattr(value, "__len__") and not isinstance(value, (str, bytes)):
                try:
                    print("  Số phần tử:", len(value))
                except Exception:
                    pass
    else:
        print("Thuộc tính:", [
            x for x in dir(model)
            if not x.startswith("_")
        ][:30])
