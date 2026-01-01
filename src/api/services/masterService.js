import client from '../client';

const masterService = {
    getMasterData: async (type) => {
        const response = await client.get('/projects/master-data/', {
            params: { type }
        });
        return response.data;
    },

    getAllMasterData: async () => {
        const response = await client.get('/projects/master-data/');
        return response.data;
    }
};

export default masterService;
