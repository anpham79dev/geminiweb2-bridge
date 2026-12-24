/** Something in Gemini prevents this message from being delivered. The reasons are listed in the backend. */
export class DeliveryError extends Error {
  constructor(reason, detail = '') {
    super(detail || reason)
    this.reason = reason
  }
}

/** The backend answered with an error, or did not answer (status 0). */
export class BackendError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}
