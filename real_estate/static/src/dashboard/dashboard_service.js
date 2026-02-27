/** @odoo-module **/
import { registry } from "@web/core/registry";
import { memoize } from "@web/core/utils/functions";
import { reactive } from "@odoo/owl";

export const realEstateDashboardService = {
    dependencies: ["orm"],
    start(env, { orm }) {
        const state = reactive({ data: {} });

        const loadStatistics = memoize(async () => {
            const result = await orm.call("estate.property", "get_dashboard_statistics", []);
            Object.assign(state.data, result);
        });

        // Tự động làm mới mỗi 10 phút
        setInterval(() => {
            loadStatistics.clear();
            loadStatistics();
        }, 10 * 60 * 1000);

        return {
            get statistics() { return state.data; },
            loadStatistics,
        };
    },
};
registry.category("services").add("real_estate_dashboard", realEstateDashboardService);