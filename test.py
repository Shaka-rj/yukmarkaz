import logging
import aiohttp
import asyncio


log = logging.getLogger('adverts')

async def show_advert(user_id: int):

    async with aiohttp.ClientSession() as session:

        async with session.post(
            'https://api.gramads.net/ad/SendPost',
            headers={
                'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI2MjkyMSIsImp0aSI6IjljYWQxZDg1LWIyNDItNDI4Ny1iN2UxLWQwOWQ4Yjk4ZWM4OSIsIm5hbWUiOiJPcGVyYXRvciIsImJvdGlkIjoiMzMwMTIiLCJodHRwOi8vc2NoZW1hcy54bWxzb2FwLm9yZy93cy8yMDA1LzA1L2lkZW50aXR5L2NsYWltcy9uYW1laWRlbnRpZmllciI6IjYyOTIxIiwibmJmIjoxNzk0NjU3NDIxLCJleHAiOjE3OTQ4NjYyMjEsImlzcyI6IlN0dWdub3YiLCJhdWQiOiJVc2VycyJ9.NSwHT6IjDInznTFi5I3FPtnFuPayinrIfo98vXswOo4',
                'Content-Type': 'application/json',
            },
            json={'SendToChatId': user_id},
        ) as response:

            if not response.ok:

                log.error('Gramads: %s' % str(await response.json()))

async def main():
    await show_advert(933737734)


if __name__ == "__main__":
    asyncio.run(main())