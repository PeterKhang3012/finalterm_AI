from task1.cnf_encoder import CNFEncoder

def show_example(n=4, limit=12):
    encoder = CNFEncoder(n)
    clauses = encoder.encode()
    print(f"N = {n}: {len(clauses)} mệnh đề. {limit} mệnh đề đầu tiên:")
    for clause in clauses[:limit]:
        text = " OR ".join(encoder.mapper.literal_to_text(lit) for lit in clause)
        print(f"   {str(clause):16} = {text}")


def show_statistics(sizes=(4, 8, 16, 32, 64)):
    print("\n  N | số biến | Hàng (R1+R2) | Cột (R3) | Chéo (R4) |   Tổng | Công thức")
    for n in sizes:
        encoder = CNFEncoder(n)
        s = encoder.statistics()
        print(f"{n:3} | {encoder.mapper.num_vars:7} | {s['Hàng (R1+R2)']:12} | {s['Cột (R3)']:8} | "
              f"{s['Chéo (R4)']:9} | {s['Tổng']:6} | {CNFEncoder.expected_total(n)}")


if __name__ == "__main__":
    show_example()
    show_statistics()
