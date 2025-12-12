import { apiClient } from './apiClient'

export const fetchAdminUsers = async () => {
	return apiClient('/users/')
}

export const updateUserStatus = async ({ id, is_locked }) => {
	return apiClient(`/users/${id}/`, {
		method: 'PATCH',
		body: { is_locked },
	})
}
