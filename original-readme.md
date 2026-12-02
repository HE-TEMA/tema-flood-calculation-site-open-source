# HE-TEMA Docker Example

This is a guide for the Horizon Europe TEMA project to create configurable Docker images for easy deployment of services on a distributed cluster. In this context, Docker images serve as portable, self-contained units of software that encapsulate all dependencies and configurations required to run a specific service. By configuring Docker images specifically for the Horizon Europe TEMA project, we ensure that the services developed as part of the project can be easily deployed and scaled across a distributed cluster environment.

For the Horizon Europe TEMA project, creating configurable Docker images allows for flexibility in deploying various services on a distributed cluster. By defining the necessary environment variables, network configurations, and other parameters within the Docker image, we enable easy customization and scaling of services based on specific deployment requirements.

## Contents
- [Description](#description)
- [Requirements](#requirements)
- [Installation](#installation)
  - [Clone the Repository](#clone-the-repository)
  - [Build Docker Image](#build-docker-image)
  - [Pushing Container Images to GHCR](#pushing-container-images-to-ghcr)
  - [Run Docker Container](#run-docker-container)
- [Usage](#usage)
  - [Get request example](#get-request-example)
  - [Post request example](#post-request-example)
  - [Interaction with the Context Broker](#interaction-with-the-context-broker)
    - [Sending Data to the Context Broker](#sending-data-to-the-context-broker)
    - [Subscribing to Context Broker Notifications](#subscribing-to-context-broker-notifications)
- [Important Notes](#important-notes)

## Description

This repository contains a Dockerized Python application that serves as a demonstration of integrating multiple services. The application showcases functionalities such as sending and receiving data, interacting with a message broker, and subscribing to notifications from the Context Broker.

The main components include:

- `Dockerfile`: This file contains instructions for building the Docker image of the application. It specifies the base image, dependencies, and commands needed to set up the application environment within a Docker container.

- `app.py`: This file contains the Python code for the application, utilizing Flask to create APIs (for guidance on usign Flask, please refer to the [official documentation](https://flask.palletsprojects.com/en/3.0.x/quickstart/)). It demonstrates functionalities such as sending and receiving data, interacting with a message broker, and subscribing to notifications from the Context Broker.

- `index.html`: This file serves as the index page of the application. It displays a simple welcome message to users accessing the application.

- `requirements.txt`: This file lists the Python packages required by the application.

By Dockerizing the application, we ensure portability and consistency across different environments, simplifying deployment and scaling. This repository serves as a practical example of integrating various services and demonstrates best practices for building scalable and interoperable software systems.

By Dockerizing the Python application, we encapsulate it within a Docker container, ensuring portability and consistency across different environments.

The demonstration includes examples of how to establish communication with external services, such as sending data to remote endpoints, receiving data from external sources, and interacting with a message broker for asynchronous communication.

Furthermore, the application illustrates how to subscribe to notifications from the Context Broker, enabling real-time updates and event-driven interactions with external systems.

Overall, this Dockerized Python application serves as a practical example of integrating various services and demonstrates best practices for building scalable and interoperable software systems.

## Requirements

To run this application, ensure that you have Docker installed on your system. The necessary Python packages are installed automatically when building the Docker image using the provided Dockerfile. You do not need to install them separately.

If you haven't yet, install Docker by following the instructions for your operating system.

- [Docker Installation Guide](https://docs.docker.com/get-docker/)

Additionally, ensure that you have a GitHub account belonging to the organization HE-TEMA, as this account is necessary to push the Docker image to the private container registry.

## Installation

### Clone the Repository
  ```bash
  git clone <repository_url>
  ```
  Replace `<repository_url>` with the URL of the repository.

### Navigate to the Repository Directory:
  ```bash
  cd <repository_directory>
  ```
  Replace `<repository_directory>` with the name of the directory where the repository was cloned.

### Build Docker Image:
  ```bash
  docker build -t <image_name> .
  ```
  Replace `<image_name>` with the desired name for your Docker image.

### Pushing Container Images to GHCR:

   A container registry is a repository—or collection of repositories—used to store and access container images. It's crucial for all Docker container creators involved in the TEMA project to consistently upload their Docker images to the private [GitHub container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry).

   To push container images to GHCR, you'll need to follow these steps:

   - Obtain Personal Access Token (PAT) by following [these instructions](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens).

   - Set the PAT environment variable to your PAT value:
     ```bash
     export PAT=<your_git_personal_access_token>
     ```

     Replace `<your_git_personal_access_token>` with your GitHub personal access token ([PAT](https://github.com/settings/tokens)).

   - Test GHCR login:
     ```bash
     echo $PAT | docker login ghcr.io -u <your_git_username> --password-stdin
     ```
     Replace `<your_git_username>` with your GitHub username.

   - Push your container image to the Container registry:
     ```bash
     docker tag <image_name> ghcr.io/he-tema/<image_name>:<image_tag>
     docker push ghcr.io/he-tema/<image_name>:<image_tag>
     ```

     Replace the following placeholders with appropriate values:
     - `<image_name>`: The name of the Docker image you want to push.
     - `<image_tag>`: The tag you want to associate with the Docker image.

     For example:

     ```bash
     # Assume your Docker image name is "my_image" and you want to tag it with version "1.0"
     docker tag my_image ghcr.io/he-tema/my_image:1.0

     # Push the tagged image to GHCR
     docker push ghcr.io/he-tema/my_image:1.0
     ```

### Run Docker Container

  To run the Docker container with your application, use the following command:

  ```bash
  docker run -p <local_port>:<PORT> \
  --name <container_name> \
  -e DEBUG=<debug_value> \
  -e PORT=<port_value> \
  -e DATABASE_HOST=<database_host_value> \
  -e DATABASE_USERNAME=<database_username_value> \
  -e DATABASE_PASSWORD=<database_password_value> \
  -e BROKER_URL=<broker_URL_value> \
  -e BROKER_ENTITY_ID=<broker_entity_ID_value> \
  -e BROKER_TYPE_ID=<broker_type_ID_value> \
  -e BROKER_SUBSCRIPTION_ID=<broker_subscription_ID_value> \
  -e CALLBACK_URL=<callback_URL_value> \
  <image_name>
  ```

  Replace the following placeholders with appropriate values:
  - `<local_port>`: The port on your local system where you want to expose the service.
  - `<PORT>`: The port value inside the Docker container where the service is running.
  - `<container_name>`: The name you want to give to the Docker container.
  - `<debug_value>`: Set to True or False depending on whether you want debugging enabled. (optional)
  - `<port_value>`: The value of the port where the service will run inside the Docker container.
  - `<database_host_value>`: The IP address or hostname of the database server.
  - `<database_username_value>`: The username used to connect to the database.
  - `<database_password_value>`: The password used to connect to the database.
  - `<broker_URL_value>`: The URL of the message broker (Please note that specific subpaths for interactions with the context broker are already configured in the code for various requests. Ensure that the `<broker_URL_value>` environment variable contains only the base URL without these subpaths).
  - `<broker_entity_ID_value>`: The ID of the entity associated with the message broker (please note that the NGSI-LD prefix `urn:ngsi-ld:` is alredy set in the entity ID).
  - `<broker_type_ID_value>`: The type of entity (topic or queue) associated with the message broker.
  - `<broker_subscription_ID_value>`: The ID of the subscription to use for receiving messages.
  - `<callback_URL_value>`: The URL to which the broker will send notifications or responses.
  - `<image_name>`: The name of the Docker image you built earlier.

  Ensure to replace each placeholder with its corresponding value before running the command.

   #### Note on Environment Variables:

  - The `<PORT>` environment variable is **mandatory** as it defines the port through which external systems can interact with the service hosted within the Docker container.

  - The `<PROCESSING_UNIT>` environment variable is set to a default value in the Dockerfile but is not specified in the docker run command because it's optional. Adjust its value according to your specific needs.

## Usage

  In your Dockerized service for the Horizon Europe TEMA project, various functions handle different types of HTTP requests sent to the service.

  The following examples illustrate how to utilize these functions using both cURL and Python requests.

  ### Ping

  The ping function serves as a simple health check endpoint for your Dockerized service, allowing you to verify its availability. The following example demonstrates how to perform a ping request using cURL to check if the service is up and running.

  1. **Using cURL:**

     To send a GET request to your Dockerized service using cURL, execute the following command:

     ```bash
     curl http://localhost:<PORT>/ping
     ```

     Replace `PORT` with the port on which your service is listening within the Docker container.

  ### Get request example

  In the following example, you will see how to use this function to return a welcome message.

  1. **Using cURL:**

     To send a GET request to your Dockerized service using cURL, execute the following command:

     ```bash
     curl http://localhost:<PORT>/get_data
     ```

     Replace `PORT` with the port on which your service is listening within the Docker container.

  2. **Using Python Requests:**

     If you prefer to make the request using Python, you can use the `requests` library. Here's an example:

     ```python
     import requests

     # URL of your Dockerized service
     url = "http://localhost:<PORT>/get_data"

     # Send a GET request to your service
     response = requests.get(url)

     # Print the response
     print(response.json())
     ```

     Replace `PORT` with the port on which your service is listening within the Docker container.

  ### Post request example

  This function allows you to send data to the service and receive a customized response based on the provided input.

  1. **Using cURL:**

     To send a GET request to your Dockerized service using cURL, execute the following command:

     ```bash
     curl -X POST -H "Content-Type: application/json" -d '{"name": "Tema"}' http://localhost:<PORT>/post_data
     ```

     Replace `PORT` with the port on which your service is listening within the Docker container.

2. **Using Python Requests:**

    If you prefer to make the request using Python, you can use the `requests` library. Here's an example:

    ```python
    import requests

    # URL of your Dockerized service
    url = "http://localhost:<PORT>/post_data"

    # Data to send in the POST request
    data = {"name": "Tema"}

    # Send a POST request to your service
    response = requests.post(url, json=data)

    # Print the response
    print(response.json())
    ```

    Replace `PORT` with the port on which your service is listening within the Docker container.

## Interaction with the Context Broker

Endpoints are provided to interact with the Orion Context Broker, enabling functionalities such as sending data to the Context Broker and subscribing to notifications from it.

### Sending Data to the Context Broker

This endpoint allows you to send data to the Orion Context Broker. The following example demonstrates how to send data to the Context Broker using cURL:

1. **Using cURL:**

   To send a POST request to your Dockerized service to send data to the Orion Context Broker, execute the following command:

   ```bash
   curl -X POST -H "Content-Type: application/json" -d '{"value": "<your_data_value>"}' http://localhost:<PORT>/send_to_context_broker
   ```

   Replace `PORT` with the port on which your service is listening within the Docker container and `your_data_value` with the actual value you want to send to the Context Broker.

2. **Sending Data to Orion Context Broker Example:**

   To send data to the Orion Context Broker, you can use the following cURL commands as examples:

   - **Creating Entity (if it doesn't exist):**

     ```bash
     curl -iX POST \
       'https://orion.tema.digital-enabler.eng.it/ngsi-ld/v1/entities' \
       -H 'Content-Type: application/json' \
       -H 'Accept: application/json' \
       -d '{
         "id": "urn:ngsi-ld:PartnerName:EntityName",
         "type": "TypeName",
         "creator": "Team name",
         "title": {
             "type": "Property",
             "value": "PropertyValue"
         },
         "description": {
             "type": "Property",
             "value": "Value of the description field"
         },
         "additionalAttribute": {
             "type": "Property",
             "value": {
                 "name": "Attribute",
                 "value": "value"
             }
         }
     }'
     ```

     This command creates an entity in the Orion Context Broker if it doesn't already exist.

   - **Updating Attributes of Existing Entity:**

     ```bash
     curl -iX POST \
       'https://orion.tema.digital-enabler.eng.it/ngsi-ld/v1/entities/urn:ngsi-ld:Partner_name:EntityName/attrs' \
       -H 'Content-Type: application/json' \
       -H 'Accept: application/json' \
       -d '{
         "title": {
             "type": "Property",
             "value": "PropertyValue"
         },
         "description": {
             "type": "Property",
             "value": "Value of the description field"
         },
         "additionalAttribute": {
             "type": "Property",
             "value": "value"
         }
     }'
     ```

     This command updates the attributes of an existing entity in the Orion Context Broker.

- Please note that specific subpaths for interactions with the context broker are already configured in the code for various requests. Ensure that the `BROKER_URL` environment variable contains only the base URL without these subpaths: `https://orion.tema.digital-enabler.eng.it`.

- Please note that the NGSI-LD prefix `urn:ngsi-ld:` is alredy set in the `BROKER_ENTITY_ID` environment variable.

- If further clarification is needed on using Orion, refer to this [document](https://docs.google.com/presentation/d/17_p_mzg6HjkggNFhxwwaQQzPL6MauDJR/edit#slide=id.p75) or the [official guide](https://fiware-orion.readthedocs.io/en/master/quick_start_guide.html). If additional assistance is required, contact the service owners.

### Subscribing to Context Broker Notifications

This endpoint allows you to subscribe to notifications from the Orion Context Broker. The following example demonstrates how to subscribe to notifications using cURL:

1. **Using cURL:**

   To send a POST request to subscribe to notifications from the Orion Context Broker, execute the following command:

   ```bash
   curl -X POST -H "Content-Type: application/json" http://localhost:<PORT>/subscribe_to_context_broker
   ```

   Replace `PORT` with the port on which your service is listening within the Docker container.

2. **Subscribe to Orion Context Broker Example:**

   To subscribe to notifications from the Orion Context Broker, execute the following command:

   ```bash
   curl -X POST 'https://orion.tema.digital-enabler.eng.it/ngsi-ld/v1/subscriptions' \
     -H 'Content-Type: application/json' \
     -d '{
       "id": "urn:ngsi-ld:Parter_name:SubscriptionID",
       "type": "Subscription",
       "name": "Subscription name",
       "description": "Subscription description",
       "entities": [
           {
               "type": "TypeName"
           }
       ],
       "notification": {
           "endpoint": {
               "uri": "callback_url",
               "accept": "application/json"
           }
       }
   }'
   ```

  This command sends a POST request to your Dockerized service to subscribe to Orion notifications. Replace `callback_url` with the URL where notifications should be sent, such as [the function](#post-request-example) `http://<your_ip_address>:<PORT>/post_data` or use the website `https://webhook.site/` for testing locally.

- Please note that specific subpaths for interactions with the context broker are already configured in the code for various requests. Ensure that the `BROKER_URL` environment variable contains only the base URL without these subpaths: `https://orion.tema.digital-enabler.eng.it`.

- Please note that the `BROKER_TYPE_ID` environment variable could be used to set `TypeName`. Replace `TypeName` with the type of entity you want to subscribe to.

- If further clarification is needed on using Orion, refer to this [document](https://docs.google.com/presentation/d/17_p_mzg6HjkggNFhxwwaQQzPL6MauDJR/edit#slide=id.p75) or the [official guide](https://fiware-orion.readthedocs.io/en/master/quick_start_guide.html). If additional assistance is required, contact the service owners.

## Important Notes

- **Security**: Proper handling of credentials and sensitive information is paramount, particularly in shared or public environments. Ensure that such details are securely managed and not inadvertently exposed.

- **Consistency**: Maintaining consistency in configuration settings is essential for the seamless operation of interconnected services. Pay close attention to IP addresses, port numbers, and URLs across all services to avoid connectivity issues and potential disruptions.

- **Documentation Guide:** It's crucial to create a clear and concise document explaining the functionality of your developed service. This document should include instructions on how to install, configure, and test the service effectively.

- **Default Values:** When setting up your service, it's essential to define default values for parameters like **port numbers**. Ensure that specific ports are reserved for proper functionality, and consider documenting environment variables in a README file following our schema. This approach provides users with clear instructions for configuring and setting up the service.

- **Global Accessibility:** Although local testing is beneficial for initial development, it's imperative to ensure that your service remains accessible on a global scale. Relying solely on local configurations can lead to discrepancies between test environments and real-world usage scenarios. Therefore, avoid hardcoding local configurations, and prioritize configurations that allow seamless access to your service from external networks. This ensures thorough validation of your service's functionality and performance across diverse conditions.
