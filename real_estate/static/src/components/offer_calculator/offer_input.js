/** @odoo-module **/
import { Component, useRef, useEffect } from "@odoo/owl";

export class OfferInput extends Component{
    static props = {
        expectedPrice: {type: Number},
        offerPrice: {type:Number},
        onPriceChange: {type:Function}
    };

    setup(){
        this.inputRef = useRef("inputOffer");

        useEffect(() => {
            if(this.props.expectedPrice >0 && this.inputRef.el){
                this.inputRef.el.focus();
                this.inputRef.el.select();
            }
        }, () => [this.props.expectedPrice]);
    }

    _onInput(ev){
        const newVal = parseFloat(ev.target.value);
        this.props.onPriceChange(isNaN(newVal)?0: newVal);
    }
    formatCurrency(value){
        return new Intl.NumberFormat('vi-VN',{style:'currency',currency:'VND'}).format(value);
    }
}

OfferInput.template="real_estate.offer_input";