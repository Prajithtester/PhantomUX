import asyncio
from phantomux.api.dsl import Simulation, Scenario, run_simulation

def main():
    scenario = Scenario(
        name="API Test",
        url="https://example.com",
        method="GET",
        headers={"User-Agent": "PhantomUX/Scripted"}
    )
    
    sim = Simulation(
        users=5,
        duration=10,
        ramp_duration=5,
        rps=0,
        scenario=scenario
    )
    
    run_simulation(sim)

if __name__ == "__main__":
    main()
