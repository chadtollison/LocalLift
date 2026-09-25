import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { QuoteActions } from "@/components/quote-actions";
import { ServiceRequestForm } from "@/components/service-request-form";
import { MissedCallRescue } from "@/components/missed-call-rescue";
import { FillMyCalendar } from "@/components/fill-my-calendar";

const options=[
  {id:"good",name:"Good",description:"Durable refresh",line_items:[{description:"Walls",amount:1200}],total:1200},
  {id:"better",name:"Better",description:"Walls and trim",line_items:[{description:"Walls",amount:1400},{description:"Trim",amount:400}],total:1800,recommended:true},
  {id:"best",name:"Best",description:"Complete finish",line_items:[{description:"Complete finish",amount:2400}],total:2400},
];

describe("customer workflows",()=>{
  it("lets a customer choose and approve one quote option",async()=>{
    const user=userEvent.setup();
    render(<QuoteActions token="demo" demo options={options}/>);
    await user.click(screen.getByRole("button",{name:/Good/}));
    await user.click(screen.getByRole("button",{name:/Approve Good/}));
    expect(await screen.findByText("Good option approved")).toBeInTheDocument();
  });

  it("moves an approved quote through deposit and scheduling",async()=>{
    const user=userEvent.setup();
    render(<QuoteActions token="demo" demo options={options} depositPercent={25}/>);
    await user.click(screen.getByRole("button",{name:/Approve Better/}));
    expect(await screen.findByText("Better option approved")).toBeInTheDocument();
    await user.click(screen.getByRole("button",{name:/Pay deposit/}));
    await user.click(screen.getByRole("button",{name:"Request this start time"}));
    expect(await screen.findByText("Project scheduled")).toBeInTheDocument();
  });

  it("attaches a project photo to the demo request flow",async()=>{
    const user=userEvent.setup();
    const {container}=render(<ServiceRequestForm slug="tollison-painting-demo" services={[{id:1,name:"Interior Painting"}]}/>);
    await user.type(screen.getByLabelText("Your name"),"Sarah Johnson");
    await user.type(screen.getByLabelText("Phone"),"662-555-0100");
    await user.type(screen.getByLabelText("Tell us about the job"),"Paint the living room");
    const input=container.querySelector('input[type="file"]') as HTMLInputElement;
    await user.upload(input,new File(["wall"],"wall.jpg",{type:"image/jpeg"}));
    await user.click(screen.getByRole("button",{name:"Send quote request"}));
    expect(await screen.findByText("Request received!")).toBeInTheDocument();
    expect(screen.getByText(/1 project photo attached/)).toBeInTheDocument();
  });

  it("turns a missed-call reply into a lead",async()=>{
    const user=userEvent.setup();
    render(<MissedCallRescue initialCalls={[]}/>);
    await user.click(screen.getByRole("button",{name:/Simulate missed call/}));
    await user.click(screen.getByRole("button",{name:/Send now/}));
    await user.click(screen.getByRole("button",{name:/Simulate customer reply/}));
    await user.click(screen.getByRole("button",{name:/Convert to lead/}));
    await waitFor(()=>expect(screen.getByText("Converted to a lead")).toBeInTheDocument());
  });

  it("launches a consent-aware fill-calendar campaign and stops at its goal",async()=>{
    const user=userEvent.setup();
    const oldDate=new Date(Date.now()-220*86400000).toISOString();
    render(<FillMyCalendar initialCustomers={[
      {id:1,name:"Linda Carter",phone:"662-555-0101",sms_opt_in:true,marketing_opt_in:true,last_service_at:oldDate,preferred_service:"Interior Painting",estimated_customer_value:850},
      {id:2,name:"Private Customer",phone:"662-555-0102",sms_opt_in:false,marketing_opt_in:false,last_service_at:oldDate,preferred_service:"Interior Painting",estimated_customer_value:900},
    ]}/>);
    expect(screen.getByText("1 eligible customers")).toBeInTheDocument();
    expect(screen.getByText("1 protected")).toBeInTheDocument();
    await user.selectOptions(screen.getByLabelText("Booking goal"),"1");
    await user.click(screen.getByRole("button",{name:"Launch to 1 customers"}));
    await user.click(screen.getByRole("button",{name:"Simulate reply"}));
    await user.click(screen.getByRole("button",{name:"Book opening"}));
    expect(screen.getByText("The openings are filled.")).toBeInTheDocument();
    expect(screen.getByText("1 / 1")).toBeInTheDocument();
  });
});
