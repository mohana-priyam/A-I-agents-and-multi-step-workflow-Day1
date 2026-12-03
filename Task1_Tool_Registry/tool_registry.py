import ast
import operator


# ==========================================
# TASK 1: TOOL REGISTRY
# ==========================================

# Mock tool functions

def search_company(name):
    companies = {
        "Zoho": 18000,
        "Google": 180000,
        "Microsoft": 220000
    }

    employees = companies.get(name)

    if employees is None:
        return {"error": f"Company {name} not found"}

    return {
        "company": name,
        "employees": employees
    }


def get_weather(city):
    weather_data = {
        "Chennai": "Sunny, 32°C",
        "Coimbatore": "Cloudy, 28°C",
        "Bangalore": "Rainy, 24°C"
    }

    return {
        "city": city,
        "weather": weather_data.get(city, "Weather unavailable")
    }


# Safe calculator using AST

def calculate(expression):

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod
    }

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numbers are allowed")
            return node.value

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in allowed_operators:
                raise ValueError("Operator not allowed")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type is ast.Pow and abs(right) > 10:
                raise ValueError("Exponent too large")

            result = allowed_operators[op_type](left, right)

            if isinstance(result, complex) or abs(result) > 1e100:
                raise ValueError("Calculation result out of range")

            return result

        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.USub):
                return -evaluate(node.operand)
            if isinstance(node.op, ast.UAdd):
                return evaluate(node.operand)

        raise ValueError("Invalid mathematical expression")

    try:
        tree = ast.parse(expression, mode="eval")
        return evaluate(tree)

    except Exception as error:
        return {"error": str(error)}


# Mock email function

def send_email(to, body):
    return {
        "status": "Email sent successfully",
        "to": to,
        "body": body
    }


# ==========================================
# TOOL REGISTRY
# ==========================================

TOOL_REGISTRY = {

    "search_company": {
        "fn": search_company,
        "schema": {
            "name": "search_company",
            "description": "Search company employee count",
            "parameters": {
                "name": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": False
    },

    "get_weather": {
        "fn": get_weather,
        "schema": {
            "name": "get_weather",
            "description": "Get city weather",
            "parameters": {
                "city": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": False
    },

    "calculate": {
        "fn": calculate,
        "schema": {
            "name": "calculate",
            "description": "Perform safe mathematical calculations",
            "parameters": {
                "expression": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": False
    },

    "send_email": {
        "fn": send_email,
        "schema": {
            "name": "send_email",
            "description": "Send an email",
            "parameters": {
                "to": {
                    "type": "string",
                    "required": True
                },
                "body": {
                    "type": "string",
                    "required": True
                }
            }
        },
        "requires_approval": True
    }
}


# ==========================================
# GET TOOL SCHEMAS
# ==========================================

def get_tool_schemas():

    schemas = []

    for tool_name, tool_details in TOOL_REGISTRY.items():
        schemas.append(tool_details["schema"])

    return schemas


# ==========================================
# EXECUTE TOOL
# ==========================================

def execute_tool(name, args):

    if name not in TOOL_REGISTRY:
        return f"Error: unknown tool"

    if not isinstance(args, dict):
        return "Error: arguments must be a dictionary"

    tool = TOOL_REGISTRY[name]

    schema = tool["schema"]["parameters"]

    # Validate required arguments
    for parameter, details in schema.items():

        if details["required"] and parameter not in args:
            return f"Error: missing required argument '{parameter}'"

    # Reject unexpected arguments
    for argument in args:
        if argument not in schema:
            return f"Error: unexpected argument '{argument}'"

    # Check argument types
    for parameter, details in schema.items():

        if parameter in args:
            if details["type"] == "string" and not isinstance(args[parameter], str):
                return f"Error: '{parameter}' must be a string"

    # Check approval requirement
    if tool["requires_approval"]:
        return f"Approval required for tool: {name}"

    try:
        return tool["fn"](**args)

    except Exception as error:
        return f"Error executing tool: {error}"


# ==========================================
# TESTING
# ==========================================

if __name__ == "__main__":

    print("TASK 1: TOOL REGISTRY")
    print("=" * 50)

    print("\nRegistered tools:")

    for name, details in TOOL_REGISTRY.items():

        if details["requires_approval"]:
            print(f"{name} (approval required)")
        else:
            print(name)

    print("\nTool schemas:")
    print(get_tool_schemas())

    print("\nTesting tool execution:")

    print(
        "\nsearch_company:",
        execute_tool("search_company", {"name": "Zoho"})
    )

    print(
        "\nget_weather:",
        execute_tool("get_weather", {"city": "Chennai"})
    )

    print(
        "\ncalculate:",
        execute_tool("calculate", {"expression": "18000*0.15"})
    )

    print(
        "\nsend_email:",
        execute_tool("send_email", {
            "to": "test@example.com",
            "body": "Hello"
        })
    )

    print(
        "\nUnknown tool:",
        execute_tool("delete_all", {})
    )

    print(
        "\nMissing argument:",
        execute_tool("search_company", {})
    )

    print("\nTASK 1 COMPLETED")

