/** @odoo-module **/

import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { renderToElement } from "@web/core/utils/render";
import { rpc } from "@web/core/network/rpc";

export class GetTopVehicles extends Interaction{
    static selector = '.vehicles_section';

    async willStart(){
        this.result = await rpc('/get_top_vehicles',{});
    }

    start(){
        if(this.result){
            this.el.replaceChildren(renderToElement("workshop.top_vehicles_data",{result:this.result}));
        }
    }
}
registry.category('public.interactions').add('workshop.get_top_vehicles',GetTopVehicles)