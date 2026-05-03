from main import MainSystem


def example_workflow(datapath,template="temp1"):
    system = MainSystem(datapath,template)
    results = system.run_all()

    print("\n=== Detailed Results ===")
    
    if results['captured']:
        print("\nCaptured HTML files:")
        if isinstance(results['captured'], list):
            for capture in results['captured']:
                if isinstance(capture, dict) and 'file' in capture:
                    print(f"  - {capture['file']}")
                else:
                    print(f"  - {capture}")
        else:
            print(f"  - {results['captured']}")
    else:
        print("\nNo HTML files captured")
    
    if results['plugins']:
        print("\nPlugin execution results:")
        for plugin_result in results['plugins']:
            if isinstance(plugin_result, dict):
                print(f"  - {plugin_result.get('plugin', 'Unknown')}: {plugin_result.get('result', 'No result')}")
            else:
                print(f"  - {plugin_result}")
    
    if results['saved']:
        print("\nSaved HTML files:")
        for saved_file in results['saved']:
            print(f"  - {saved_file}")
    else:
        print("\nNo HTML files saved")
    
    return results

def ditto_algo(file_path,selected_option):
    example_workflow(file_path,selected_option)
if __name__ == "__main__":
    example_workflow(input(),"temp1")

