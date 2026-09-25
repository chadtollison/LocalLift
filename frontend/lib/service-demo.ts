export const serviceDemo = {
  business: {id:"demo-service", name:"Tollison Painting & Repair", slug:"tollison-painting", business_type:"painting",
    tagline:"Clean lines. Honest work. Local people.", description:"Locally owned painting and repair service for families and businesses across Mathiston and surrounding communities.",
    phone:"662-555-0147", email:"hello@tollisonpainting.demo", city:"Mathiston", state:"MS", postal_code:"39752",
    full_address:"Mathiston, MS 39752", hours:{"Monday–Friday":"7am–6pm","Saturday":"By appointment","Sunday":"Closed"},
    website_template:"bold_trade",logo_text:"TP",brand:{primary:"#0754d8",accent:"#ef233c"},
    service_area_cities:["Mathiston","Eupora","Ackerman","Starkville"],service_radius_miles:45,free_travel_miles:15,travel_fee:"25.00"},
  services:[
    {id:1,name:"Interior Painting",description:"Rooms, trim, ceilings, cabinets, and complete interiors.",category:"Painting",price:"0.00"},
    {id:2,name:"Exterior Painting",description:"Siding, brick, shutters, porches, and exterior trim.",category:"Painting",price:"0.00"},
    {id:3,name:"Drywall Repair",description:"Patch holes and repair damaged drywall before painting.",category:"Repairs",price:"0.00"},
    {id:4,name:"Pressure Washing",description:"Prepare exterior surfaces and refresh concrete or siding.",category:"Exterior",price:"0.00"}],
  reviews:[{id:1,customer_name:"Sarah J.",rating:5,comment:"Quick quote, dependable schedule, and our living room looks brand new.",source:"direct"}],
  portfolio:[
    {id:1,title:"Living room transformation",description:"Repaired damaged walls and replaced dark gray with a warm, bright finish.",service:"Interior Painting",before_image_url:"https://images.unsplash.com/photo-1586023492125-27b2c045efd7?auto=format&fit=crop&w=900&q=80",after_image_url:"https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=900&q=80"},
    {id:2,title:"Exterior refresh",description:"Prepared and repainted siding, shutters, and porch trim.",service:"Exterior Painting",before_image_url:"https://images.unsplash.com/photo-1564013799919-ab600027ffc6?auto=format&fit=crop&w=900&q=80",after_image_url:"https://images.unsplash.com/photo-1570129477492-45c003edd2be?auto=format&fit=crop&w=900&q=80"}
  ]
};
