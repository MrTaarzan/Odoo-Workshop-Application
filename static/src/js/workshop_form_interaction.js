/** @odoo-module **/

import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";

export class CreateJobOrderInteraction extends Interaction {
    static selector = ".js_create_job_order_form";

    dynamicContent = {
        "select[name='customer_id']": {
            "t-on-change": (ev) => this.onCustomerChange(ev),
        },
        "select[name='vehicle_id']": {
            "t-on-change": (ev) => this.onVehicleChange(ev),
        },
        "select[name='job_type_id']": {
            "t-on-change": (ev) => this.onJobTypeChange(ev),
        },
    };

    setup() {
        this.customerSelect = this.el.querySelector("select[name='customer_id']");
        this.vehicleSelect = this.el.querySelector("select[name='vehicle_id']");
        this.jobTypeSelect = this.el.querySelector("select[name='job_type_id']");
        this.baySelect = this.el.querySelector("select[name='workshop_bay_id']");

        this.allVehicleOptions = Array.from(
            this.vehicleSelect.querySelectorAll("option[value]:not([value=''])")
        );
        this.allBayOptions = Array.from(
            this.baySelect.querySelectorAll("option[value]:not([value=''])")
        )
    }

    onCustomerChange() {
        const selectedCustomerId = this.customerSelect.value;
        const currentVehicleId = this.vehicleSelect.value;
        let currentVehicleStillValid = false;

        this.allVehicleOptions.forEach((option) => {
            const optionCustomerId = option.dataset.customerId;
            const isMatch = !selectedCustomerId || optionCustomerId === selectedCustomerId;

            option.hidden = !isMatch;
            option.disabled = !isMatch;

            if (isMatch && option.value === currentVehicleId) {
                currentVehicleStillValid = true;
            }
        });

        if (!currentVehicleStillValid) {
            this.vehicleSelect.value = "";
        }
    }

    onVehicleChange() {
        const selectedOption = this.vehicleSelect.selectedOptions[0];
        if (!selectedOption || !selectedOption.value) {
            return;
        }

        const ownerId = selectedOption.dataset.customerId;
        if (ownerId && this.customerSelect.value !== ownerId) {
            this.customerSelect.value = ownerId;

            this.onCustomerChange();
        }
    }
    onJobTypeChange(){
        const selectedJobTypeId = this.jobTypeSelect.value;
        this.baySelect.value = "";
        if (!selectedJobTypeId){
            this.baySelect.disabled=true;
            return;
        }
        this.baySelect.disabled=false;

        for(const option of this.allBayOptions){
            const supportedJobIds = (option.dataset.jobTypes || "").split(",");
            const isSupported = supportedJobIds.includes(selectedJobTypeId);
            option.hidden = !isSupported
            option.disabled = !isSupported
        }
    }
}

registry
    .category("public.interactions")
    .add("workshop.create_job_order_interaction", CreateJobOrderInteraction);

export class CreateAppointmentInteration extends Interaction {
    static selector = ".js_create_appointment_form";

    dynamicContent = {
        "select[name='customer_id']": {
            "t-on-change": (ev) => this.onCustomerChange(ev),
        },
        "select[name='vehicle_id']": {
            "t-on-change": (ev) => this.onVehicleChange(ev),
        },
        "input.dates": {
            't-on-change': (ev) => this.onDatesChange(ev),
        }
    };

    setup() {
        this.customerSelect = this.el.querySelector("select[name='customer_id']");
        this.vehicleSelect = this.el.querySelector("select[name='vehicle_id']");
        this.startDate = this.el.querySelector("input[id='start_date']");
        this.endDate = this.el.querySelector("input[id='end_date']");

        this.allVehicleOptions = Array.from(
            this.vehicleSelect.querySelectorAll("option[value]:not([value=''])")
        );
    }

    onCustomerChange() {
        const selectedCustomerId = this.customerSelect.value;
        const currentVehicleId = this.vehicleSelect.value;
        let currentVehicleStillValid = false;

        this.allVehicleOptions.forEach((option) => {
            const optionCustomerId = option.dataset.customerId;
            const isMatch = !selectedCustomerId || optionCustomerId === selectedCustomerId;

            option.hidden = !isMatch;
            option.disabled = !isMatch;

            if (isMatch && option.value === currentVehicleId) {
                currentVehicleStillValid = true;
            }
        });

        if (!currentVehicleStillValid) {
            this.vehicleSelect.value = "";
        }
    }

    onVehicleChange() {
        const selectedOption = this.vehicleSelect.selectedOptions[0];
        if (!selectedOption || !selectedOption.value) {
            return;
        }

        const ownerId = selectedOption.dataset.customerId;
        if (ownerId && this.customerSelect.value !== ownerId) {
            this.customerSelect.value = ownerId;

            this.onCustomerChange();
        }
    }

    onDatesChange() {
        const start = this.startDate?.value;
        const end = this.endDate?.value;
        if(start > end){
            this.endDate.value = start;
        }
        else{
            console.log('Valid');
        }
    }
}

registry
    .category("public.interactions")
    .add("workshop.create_appointment_interaction", CreateAppointmentInteration);
