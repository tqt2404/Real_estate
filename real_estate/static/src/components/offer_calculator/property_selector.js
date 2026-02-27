/**@odoo-module **/
import { Component } from "@odoo/owl";

export class PropertySelector extends Component{
    static props = {
        properties : {type:Array},
        selectedID : {type:[Number,Boolean]},
        onSelect:{type:Function}
    };
    _onChange(ev){
        this.props.onSelect(parseInt(ev.target.value));
    }
}

PropertySelector.template = "real_estate.property_selector";