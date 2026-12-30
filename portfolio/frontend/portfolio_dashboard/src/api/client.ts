import axios from 'axios';

const client = axios.create({
  baseURL: "https://0q7a39fgt5.execute-api.eu-west-1.amazonaws.com",
  headers: { "content-type": "application/json" }

})

export default client;