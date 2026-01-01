import client from '../client';

const userService = {
    getAllUsers: async (params = {}) => {
        const response = await client.get('/users/', { params });
        return response.data;
    },

    getUsersBySubAdminRole: async (subAdminRole) => {
        const response = await client.get('/users/', {
            params: { sub_admin_role: subAdminRole }
        });
        return response.data;
    },

    getUsersByRole: async (role) => {
        const response = await client.get('/users/', {
            params: { role: role }
        });
        return response.data;
    },

    getUserById: async (id) => {
        const response = await client.get(`/users/${id}/`);
        return response.data;
    },

    inviteUser: async (userData) => {
        const response = await client.post('/users/invite/', userData);
        return response.data;
    },

    updateUser: async (id, userData) => {
        const response = await client.put(`/users/${id}/`, userData);
        return response.data;
    }
};

export default userService;
