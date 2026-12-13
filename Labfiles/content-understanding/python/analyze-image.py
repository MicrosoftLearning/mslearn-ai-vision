import sys, os
from dotenv import load_dotenv

# Add references
from azure.ai.contentunderstanding import ContentUnderstandingClient
from azure.ai.contentunderstanding.models import AnalysisInput, AnalysisResult
from azure.core.exceptions import AzureError
from azure.identity import DefaultAzureCredential


def main():
    # Clear the console
    os.system('cls' if os.name == 'nt' else 'clear')

    # Get configuration settings 
    load_dotenv()
    endpoint = os.getenv("ENDPOINT")
    analyzer_id = os.getenv("ANALYZER")
    api_version = "2025-11-01"

    

    # Set up Content Understanding client
    credential = DefaultAzureCredential()
    client = ContentUnderstandingClient(
        endpoint=endpoint,
        credential=credential,
        api_version=api_version)
    
    

    while True:
        file_no = input('\nChoose a file (1, 2, or 3), or anything else to exit: ')
        if file_no not in ["1", "2", "3"]:
            break

        file_path = f"images/image{file_no}.jpg"

        with open(file_path, "rb") as f:
            file_bytes = f.read()

        print(f"Analyzing with {analyzer_id} analyzer...")
        print(f"  File: {file_path}\n")


        # Analyze the file
        try:
            poller = client.begin_analyze(
                analyzer_id=analyzer_id,
                inputs=[AnalysisInput(data=file_bytes)],
            )
            result: AnalysisResult = poller.result()
        except AzureError as err:
            print(f"[Azure Error]: {err.message}")
            sys.exit(1)
        except Exception as ex:
            print(f"[Unexpected Error]: {ex}")
            sys.exit(1)

        for field in result.contents[0].fields:
            if field == "Description":
                print(f"{field}:\n{result.contents[0].fields[field].value_string}\n")
            elif field == "Tags":
                print(f"{field}:")
                tags_field = result.contents[0].fields[field]
                if tags_field.field_type == "array":
                    tags = [tag.value_string for tag in tags_field.value_array]
                else:
                    tags = tags_field.value_string.split(",")

                for tag in tags:
                    print("  -", tag.strip())




if __name__ == "__main__":
    main()
