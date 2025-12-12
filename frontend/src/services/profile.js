import { apiClient } from './apiClient'

export const fetchProfile = async () => {
	return apiClient('/profile/')
}
