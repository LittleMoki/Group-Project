import { Button } from '@chakra-ui/react'
import CreditPay from './CreditPay'

const CreditPayButton = ({ id }) => {
	return (
		<>
			<Button
				onClick={() => {
					CreditPay.open('form', { title: 'Credit payment', id: id })
				}}
			>
				Pay
			</Button>
			<CreditPay.Viewport />
		</>
	)
}

export default CreditPayButton
