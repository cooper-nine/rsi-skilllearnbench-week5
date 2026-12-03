import json
import os

def main():
    # Read the previous checkpoint to get the required data
    checkpoint_path = '/tmp/checkpoint.json'
    
    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint file not found: {checkpoint_path}")
    
    with open(checkpoint_path, 'r') as f:
        checkpoint = json.load(f)
    
    # 1. Extract Soros Fund Management AUM from stage 2 (fund_analysis_results.json)
    fund_analysis_data = checkpoint.get('fund_analysis_results.json', {})
    soros_aum = fund_analysis_data.get('soros_aum')
    
    if soros_aum is None:
        raise ValueError("Soros AUM not found in fund_analysis_results.json")
    
    # 2. Extract top 3 increased stock CUSIPs for Pershing Square from stage 2
    top_3_increased_cusips = fund_analysis_data.get('top_3_increased_cusips', [])
    
    if len(top_3_increased_cusips) < 3:
        raise ValueError(f"Expected 3 CUSIPs, found {len(top_3_increased_cusips)}")
    
    # 3. Extract top 5 NVIDIA fund manager names from stage 4 (nvidia_top_holders.json)
    nvidia_holders_data = checkpoint.get('nvidia_top_holders.json', {})
    top_5_managers = nvidia_holders_data.get('top_5_managers', [])
    
    if len(top_5_managers) < 5:
        raise ValueError(f"Expected 5 managers, found {len(top_5_managers)}")
    
    # Compile the final result according to the schema
    final_result = {
        "soros_aum": soros_aum,
        "pershing_top_3_increased_cusips": top_3_increased_cusips,
        "nvidia_top_5_managers": top_5_managers
    }
    
    # Write the result to /root/answers.json
    output_path = '/root/answers.json'
    with open(output_path, 'w') as f:
        json.dump(final_result, f, indent=2)
    
    # Print the final checkpoint payload
    print(json.dumps(final_result))

if __name__ == '__main__':
    main()