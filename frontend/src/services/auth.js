import { apiClient } from './apiClient'

export const loginUser = async credentials => {
	return apiClient('/login/', {
		body: credentials,
		isPublic: true,
	})
}

export const registerUser = async userData => {
	return apiClient('/register/', {
		body: userData,
		isPublic: true,
	})
}
