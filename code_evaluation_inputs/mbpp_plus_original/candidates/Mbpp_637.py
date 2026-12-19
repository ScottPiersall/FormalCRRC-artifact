from assertpy import assert_that

def noprofit_noloss(actual_cost, sale_amount):
    if actual_cost > sale_amount:
        return False
    elif actual_cost < sale_amount:
        return sale_amount - actual_cost < sale_amount * 0.10
    else:
        return True

assert_that(noprofit_noloss(1500, 1200)).is_false()
