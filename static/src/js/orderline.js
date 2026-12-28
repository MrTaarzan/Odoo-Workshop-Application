import { patch } from "@web/core/utils/patch";
import { Orderline } from "@point_of_sale/app/components/orderline/orderline";

patch(Orderline.prototype, {
    get lineScreenValues() {
        const values = super.lineScreenValues;
        if (!Object.keys(values).length){
            return values;
        }
        values.spare_type = this.line.product_id.spare_type || '';
        return values;
    }
});