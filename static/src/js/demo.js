/** @odoo-module **/
// import { Interaction } from "@web/public/interaction";
// import { registry } from "@web/core/registry";
// export class NewDemo extends Interaction{
//     static selector = "#demo_btn";
//
//     setup(){
//         this.clicks = 0;
//     }
//     dynamicContent = {
//         _root: {
//             't-on-click': () => {
//                 this.clicks++;
//                 console.log(`Clicked ${this.clicks} Times`);
//             },
//         },
//     };
// }
// registry.category('public.interactions').add('workshop.click_count',NewDemo);

// import { registry } from "@web/core/registry";
// const myService = {
//     dependencies: ["notification"],
//     start(env, { notification }) {
//         let counter = 1;
//         setInterval(() => {
//             console.log(`Tick Tock ${counter}`);
//             notification.add(`Tick Tock ${counter++}`);
//         }, 5000);
//     }
// };
// registry.category("services").add("myService", myService);