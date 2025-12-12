import { apiClient } from './apiClient'

export const fetchTransactions = async () => {
	return apiClient('/transactions/')
}
