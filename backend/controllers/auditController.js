const { AuditLog } = require("../models");

/**
 * Helper function to write audit logs to MongoDB
 * @param {Object} param0 Log information
 */
exports.recordLog = async ({ userId, username, action, details, req }) => {
  try {
    const ipAddress = req ? (req.headers["x-forwarded-for"] || req.socket.remoteAddress) : "local";
    
    const log = new AuditLog({
      userId: userId || "SYSTEM",
      username: username || "SYSTEM",
      action,
      details,
      ipAddress
    });
    
    await log.save();
    console.log(`[AUDIT LOG] ${action} by ${username || 'SYSTEM'} - ${details}`);
  } catch (error) {
    console.error("Failed to write audit log:", error.message);
  }
};
