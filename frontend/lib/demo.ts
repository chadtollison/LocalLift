export const demo = {
  business: {
    id: "demo", name: "Tollison Painting & Repair", slug: "tollison-painting", business_type: "painting",
    tagline: "Clean lines. Honest work. Local people.", description: "Locally owned painting and repair service for families and businesses across Mathiston and nearby communities.",
    phone: "662-555-0147", email: "hello@tollisonpainting.demo", street: "", city: "Mathiston",
    state: "MS", postal_code: "39752", full_address: "Mathiston, MS 39752",
    hours: {"Monday–Friday": "7am–6pm", "Saturday": "By appointment", "Sunday": "Closed"}, delivery_paused: false,
  },
  metrics: { revenue: "6842.70", orders: 143, customers: 318, rating: 4.8 },
  catalog: [
    {id: 1, name: "Interior Painting", description: "Rooms, trim, ceilings, and complete interiors.", category: "Painting", price: "0.00", active: true},
    {id: 2, name: "Exterior Painting", description: "Siding, brick, shutters, and exterior trim.", category: "Painting", price: "0.00", active: true},
    {id: 3, name: "Drywall Repair", description: "Patch holes and repair damaged drywall before painting.", category: "Repairs", price: "0.00", active: true},
    {id: 4, name: "Pressure Washing", description: "Prepare exterior surfaces and refresh concrete areas.", category: "Exterior", price: "0.00", active: true},
  ],
  orders: [{id: 1043, customer_name: "Jamie Carter", status: "confirmed", total: "850.00", created_at: new Date().toISOString()}],
  reviews: [{id: 1, customer_name: "Emily R.", rating: 5, comment: "They showed up when they said they would, kept everything clean, and the rooms look brand new.", source: "google"}],
  campaigns: [{id: 1, title: "Fall Exterior Openings", content: "A few exterior painting spots are open before colder weather arrives.", platforms: ["google", "facebook"], status: "draft"}],
  integrations: ["google", "facebook", "instagram", "twilio"].map((provider, id) => ({id, provider, status: "demo", external_account_name: provider === "instagram" ? "@tollisonpainting" : "Tollison Painting & Repair"})),
  leads: [
    {id:"lead-1",customer_name:"Sarah Johnson",customer_email:"sarah@example.com",customer_phone:"662-555-0199",service:"Interior Painting",description:"Living room, hallway, and trim.",service_address:"125 County Road, Mathiston, MS",source:"website",priority:"normal",status:"quote_ready",created_at:new Date().toISOString(),photos:[]},
    {id:"lead-2",customer_name:"Robert Lee",customer_email:"",customer_phone:"662-555-0177",service:"Exterior Painting",description:"Need a quote for shutters and porch trim in Eupora.",service_address:"Eupora, MS",source:"missed_call",priority:"normal",status:"submitted",created_at:new Date(Date.now()-86400000).toISOString(),photos:[]},
    {id:"lead-3",customer_name:"Amanda Davis",customer_email:"amanda@example.com",customer_phone:"662-555-0166",service:"Drywall Repair",description:"Repair water-damaged ceiling area before painting.",service_address:"Mathiston, MS",source:"facebook",priority:"high",status:"contacted",created_at:new Date(Date.now()-172800000).toISOString(),photos:[]},
  ],
  appointments:[
    {id:1,customer_name:"Sarah Johnson",service:"Site visit — Interior Painting",starts_at:new Date(Date.now()+86400000).toISOString(),status:"confirmed"},
    {id:2,customer_name:"Robert Lee",service:"Exterior estimate",starts_at:new Date(Date.now()+2*86400000).toISOString(),status:"booked"},
    {id:3,customer_name:"Amanda Davis",service:"Drywall repair",starts_at:new Date(Date.now()+4*86400000).toISOString(),status:"booked"},
  ],
  customers_detail:[
    {id:101,name:"Linda Carter",email:"linda@example.com",phone:"662-555-0120",sms_opt_in:true,marketing_opt_in:true,last_service_at:new Date(Date.now()-190*86400000).toISOString(),preferred_service:"Interior Painting",estimated_customer_value:"850.00",tags:["past customer","interior"]},
    {id:102,name:"James Brooks",email:"james@example.com",phone:"662-555-0121",sms_opt_in:true,marketing_opt_in:true,last_service_at:new Date(Date.now()-240*86400000).toISOString(),preferred_service:"Exterior Painting",estimated_customer_value:"1600.00",tags:["past customer","exterior"]},
    {id:103,name:"Angela Reed",email:"angela@example.com",phone:"662-555-0122",sms_opt_in:true,marketing_opt_in:true,last_service_at:new Date(Date.now()-125*86400000).toISOString(),preferred_service:"Pressure Washing",estimated_customer_value:"325.00",tags:["past customer","washing"]},
    {id:104,name:"Tom Harris",email:"tom@example.com",phone:"662-555-0123",sms_opt_in:true,marketing_opt_in:true,last_service_at:new Date(Date.now()-210*86400000).toISOString(),preferred_service:"Drywall Repair",estimated_customer_value:"475.00",tags:["past customer","repair"]},
    {id:105,name:"Privacy First",email:"private@example.com",phone:"662-555-0124",sms_opt_in:false,marketing_opt_in:false,last_service_at:new Date(Date.now()-300*86400000).toISOString(),preferred_service:"Interior Painting",estimated_customer_value:"900.00",tags:["do not market"]},
  ],
  reactivation_campaigns:[],
  missed_calls:[{id:1,caller_name:"Robert Lee",caller_phone:"662-555-0177",status:"replied",rescue_message:"Thanks for calling. Reply with the service you need and your town.",customer_reply:"Need a quote to paint a bedroom in Eupora.",created_at:new Date().toISOString()}],
  weather: [], audit: [],
};
export type Bootstrap = typeof demo;
