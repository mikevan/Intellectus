"""Controlled inventory reference application, JSON Lines on stdin/stdout."""
import json
import sys


class Inventory:
    def __init__(self):
        self.products = {}
        self.orders = {}

    def handle(self, request):
        shapes = {
            'register': {'product', 'quantity'}, 'reserve': {'order', 'product', 'quantity'},
            'fulfill': {'order'}, 'cancel': {'order'}, 'replenish': {'product', 'quantity'},
            'inspect': set(),
        }
        if not isinstance(request, dict) or not isinstance(request.get('op'), str):
            return self.error('invalid_request')
        op = request['op']
        if op not in shapes or set(request) != shapes[op] | {'op'}:
            return self.error('invalid_request')
        for field in shapes[op]:
            value = request[field]
            if field == 'quantity':
                if type(value) is not int or value <= 0:
                    return self.error('invalid_request')
            elif not isinstance(value, str) or not value:
                return self.error('invalid_request')
        if op == 'inspect':
            return {'ok': True, 'products': self.products, 'orders': self.orders}
        if op == 'register':
            product = request['product']
            if product in self.products:
                return self.error('duplicate_product')
            self.products[product] = {'available': request['quantity'], 'reserved': 0, 'fulfilled': 0}
        elif op == 'replenish':
            product = request['product']
            if product not in self.products:
                return self.error('unknown_product')
            self.products[product]['available'] += request['quantity']
        elif op == 'reserve':
            order, product, quantity = request['order'], request['product'], request['quantity']
            if order in self.orders:
                return self.error('duplicate_order')
            if product not in self.products:
                return self.error('unknown_product')
            stock = self.products[product]
            if stock['available'] < quantity:
                return self.error('insufficient_inventory')
            stock['available'] -= quantity
            stock['reserved'] += quantity
            self.orders[order] = {'product': product, 'quantity': quantity, 'status': 'reserved'}
        else:
            order = request['order']
            if order not in self.orders:
                return self.error('unknown_order')
            entry = self.orders[order]
            if entry['status'] != 'reserved':
                return self.error('invalid_order_state')
            stock = self.products[entry['product']]
            quantity = entry['quantity']
            stock['reserved'] -= quantity
            if op == 'fulfill':
                stock['fulfilled'] += quantity
                entry['status'] = 'fulfilled'
            else:
                stock['available'] += quantity
                entry['status'] = 'cancelled'
        return {'ok': True}

    @staticmethod
    def error(code):
        return {'ok': False, 'error': code}


def main():
    inventory = Inventory()
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except (ValueError, TypeError):
            result = inventory.error('invalid_request')
        else:
            result = inventory.handle(request)
        print(json.dumps(result, ensure_ascii=True), flush=True)


if __name__ == '__main__':
    main()
