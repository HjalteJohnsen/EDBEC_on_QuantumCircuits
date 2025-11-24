from timeit import Timer

def timeFncCall(stmt, number):
    i_t_1 = Timer(stmt)
    try:
        return i_t_1.timeit(number)
    except Exception:
        return i_t_1.print_exc()