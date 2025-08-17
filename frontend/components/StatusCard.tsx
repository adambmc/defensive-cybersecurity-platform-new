interface StatusCardProps {
  title: string;
  status: string;
  color: 'green' | 'red' | 'yellow' | 'gray';
  details?: Array<{ label: string; value: string }>;
}

export default function StatusCard({ title, status, color, details }: StatusCardProps) {
  const getStatusColor = (color: string) => {
    switch (color) {
      case 'green': return 'bg-green-100 text-green-800 border-green-200';
      case 'red': return 'bg-red-100 text-red-800 border-red-200';
      case 'yellow': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getIndicatorColor = (color: string) => {
    switch (color) {
      case 'green': return 'bg-green-500';
      case 'red': return 'bg-red-500';
      case 'yellow': return 'bg-yellow-500';
      default: return 'bg-gray-500';
    }
  };

  return (
    <div className={`border-l-4 ${getStatusColor(color)} border rounded-md p-4`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <div className={`w-3 h-3 rounded-full ${getIndicatorColor(color)} mr-3`} />
          <div>
            <h3 className="text-sm font-medium">{title}</h3>
            <p className="text-lg font-semibold capitalize">{status}</p>
          </div>
        </div>
        
        {details && (
          <div className="text-right">
            {details.map((detail, index) => (
              <div key={index} className="text-xs">
                <span className="text-gray-600">{detail.label}:</span>{' '}
                <span className="font-medium">{detail.value}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}